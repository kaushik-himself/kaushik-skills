"""Local state, leases, MR revision tracking, and Slack ask ledger for MR Review Queue."""

import argparse
import json
import os
import re
import secrets
import sqlite3
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


DEFAULT_STATE_DIR = os.environ.get(
    "MR_REVIEW_QUEUE_STATE_DIR",
    "/Users/kaushik/.local/state/mr-review-queue",
)
DEFAULT_REVIEWS_DIR = os.environ.get(
    "MR_REVIEW_QUEUE_REVIEWS_DIR",
    "/Users/kaushik/Code/.claude/code-reviews",
)
DEFAULT_REVIEWER = "k15n"
DEFAULT_DB = str(Path(DEFAULT_STATE_DIR) / "state.sqlite3")
PACIFIC = ZoneInfo("America/Los_Angeles")
LEASE_SECONDS = 1200  # 20 minutes
OVERLAP_MINUTES = 5
DEFAULT_INITIAL_LOOKBACK_MINUTES = 120  # 2 hours
MAX_REASON_CHARS = 500
DRAFTED_ARCHIVE_DAYS = 14
RUN_RETENTION_DAYS = 14
ALERT_CONSECUTIVE_FAILURES = 3
ALERT_STALE_HOURS = 6

ASK_STATUSES = (
    "open",
    "blocked_existing_draft",
    "blocked_access",
    "drafted",
    "resolved",
    "archived_stale",
)
ACTIONABLE_ASK_STATUSES = ("open", "blocked_existing_draft")

MR_VERDICTS = (
    "Approve",
    "Approve with nits",
    "Request changes",
    "Blocked",
    "failed",
    "pending",
)

CORE_LANES = (
    "dm_and_mpim",
    "mentions",
    "participated_threads",
    "review_channels",
    "unreads_canary",
    "gitlab_reviewer_assignments",
)


def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def parse_time_flexible(value):
    """Parse an ISO-8601 timestamp or Unix epoch (float/str) into UTC datetime."""
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.astimezone(timezone.utc)
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(float(value), tz=timezone.utc)
    text = str(value).strip()
    if not text:
        return None
    if re.fullmatch(r"\d+(?:\.\d+)?", text):
        return datetime.fromtimestamp(float(text), tz=timezone.utc)
    return parse_time(text)


def iso(value):
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def unix_str(value):
    return f"{value.astimezone(timezone.utc).timestamp():.3f}"


def sanitize_text(text):
    compact = re.sub(r"\s+", " ", (text or "").strip())
    if len(compact) <= MAX_REASON_CHARS:
        return compact
    return compact[: MAX_REASON_CHARS - 3].rstrip() + "..."


def local_date_range(start_utc, end_utc, tz=PACIFIC):
    start_day = start_utc.astimezone(tz).date()
    end_day = end_utc.astimezone(tz).date()
    days = []
    cur = start_day
    while cur <= end_day:
        days.append(cur.isoformat())
        cur += timedelta(days=1)
    return days


def is_work_hours_pt(now_utc):
    local = now_utc.astimezone(PACIFIC)
    return local.weekday() < 5 and 9 <= local.hour < 17


def evaluate_alerts(meta, now_utc):
    reasons = []
    failures = int(meta.get("consecutive_failures", "0") or 0)
    if failures >= ALERT_CONSECUTIVE_FAILURES:
        reasons.append(f"{failures} consecutive incomplete/abandoned runs.")
    last_success = meta.get("last_success")
    if last_success and is_work_hours_pt(now_utc):
        age_hours = (now_utc - parse_time(last_success)).total_seconds() / 3600.0
        if age_hours > ALERT_STALE_HOURS:
            reasons.append(
                f"Last successful scan was {age_hours:.1f} hours ago during work hours."
            )
    return bool(reasons), reasons


def connect(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS runs (
            token TEXT PRIMARY KEY,
            owner TEXT,
            started_at TEXT,
            heartbeat_at TEXT,
            until_at TEXT,
            scan_from TEXT,
            status TEXT,
            evidence TEXT
        );
        CREATE TABLE IF NOT EXISTS lease (
            singleton INTEGER PRIMARY KEY CHECK(singleton=1),
            token TEXT,
            expires REAL
        );
        CREATE TABLE IF NOT EXISTS meta (
            key TEXT PRIMARY KEY,
            value TEXT
        );
        CREATE TABLE IF NOT EXISTS mr_reviews (
            project TEXT NOT NULL,
            mr_iid INTEGER NOT NULL,
            head_sha TEXT NOT NULL,
            base_sha TEXT,
            title TEXT,
            author TEXT,
            web_url TEXT,
            verdict TEXT NOT NULL,
            report_path TEXT,
            summary TEXT,
            reviewed_at TEXT,
            updated_at TEXT,
            PRIMARY KEY(project, mr_iid, head_sha)
        );
        CREATE INDEX IF NOT EXISTS idx_mr_reviews_project_iid
            ON mr_reviews(project, mr_iid, updated_at DESC);
        CREATE TABLE IF NOT EXISTS slack_asks (
            channel TEXT NOT NULL,
            parent TEXT NOT NULL,
            project TEXT,
            mr_iid INTEGER,
            reviewed_head_sha TEXT,
            status TEXT NOT NULL,
            link TEXT,
            reason TEXT,
            report TEXT,
            draft_id TEXT,
            last_message_ts TEXT,
            created_at TEXT,
            last_checked_at TEXT,
            last_drafted_at TEXT,
            updated_at TEXT,
            PRIMARY KEY(channel, parent)
        );
        CREATE INDEX IF NOT EXISTS idx_slack_asks_mr
            ON slack_asks(project, mr_iid);
        CREATE TABLE IF NOT EXISTS mr_ignores (
            project TEXT NOT NULL,
            mr_iid INTEGER NOT NULL,
            reason TEXT,
            ignored_at TEXT,
            PRIMARY KEY(project, mr_iid)
        );
        """
    )
    return db


def is_quiet_run(status, alert_required, evidence_data):
    """Return True when a finished run needs no user attention in Recent chats."""
    if status != "complete" or alert_required:
        return False
    for key in ("reviews_completed", "new_drafts", "blockers"):
        if evidence_data.get(key):
            return False
    return True


def archive_current_conversation(env=None, timeout=5):
    """Best-effort archive of the calling Antigravity conversation via ConversationService."""
    env = os.environ if env is None else env
    addr = env.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
    csrf = env.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
    conv_id = env.get("ANTIGRAVITY_CONVERSATION_ID", "").strip()
    if not (addr and csrf and conv_id):
        return {"archived": False, "reason": "missing_env"}

    payload = json.dumps(
        {
            "conversationId": conv_id,
            "annotations": {"archived": True},
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        f"http://{addr}/product.v1.ConversationService/UpdateConversation",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Connect-Protocol-Version": "1",
            "x-antigravity-csrf-token": csrf,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if 200 <= resp.status < 300:
                return {"archived": True, "conversation_id": conv_id}
            return {"archived": False, "error": f"HTTP {resp.status}"}
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {"archived": False, "error": str(exc)}


def start(
    db,
    owner,
    at=None,
    initial_lookback_minutes=DEFAULT_INITIAL_LOOKBACK_MINUTES,
    now=None,
    auto_archive=False,
    archive_fn=None,
):
    now = now.astimezone(timezone.utc) if now else datetime.now(timezone.utc)
    heartbeat = parse_time(at) if at else now
    until = max(heartbeat, now)

    db.execute("BEGIN IMMEDIATE")
    lease = db.execute("SELECT * FROM lease").fetchone()
    reclaimed = None
    if lease:
        if lease["expires"] > now.timestamp():
            db.rollback()
            res = {
                "status": "busy",
                "holder": lease["token"],
                "expires_at": iso(
                    datetime.fromtimestamp(lease["expires"], tz=timezone.utc)
                ),
            }
            if auto_archive:
                arch = (archive_fn or archive_current_conversation)()
                res["conversation_archived"] = bool(arch.get("archived"))
                res["conversation_archive_detail"] = arch
            return res
        reclaimed = lease["token"]
        db.execute(
            "UPDATE runs SET status='abandoned' WHERE token=? AND status='running'",
            (reclaimed,),
        )
        prev_fail = db.execute(
            "SELECT value FROM meta WHERE key='consecutive_failures'"
        ).fetchone()
        new_fail = (int(prev_fail["value"]) if prev_fail else 0) + 1
        db.execute(
            "INSERT OR REPLACE INTO meta VALUES ('consecutive_failures',?)",
            (str(new_fail),),
        )
        db.execute("DELETE FROM lease WHERE singleton=1")

    meta = dict(db.execute("SELECT key, value FROM meta").fetchall())
    if meta.get("last_success"):
        scan_from = parse_time(meta["last_success"]) - timedelta(
            minutes=OVERLAP_MINUTES
        )
        if scan_from > until:
            scan_from = until - timedelta(minutes=OVERLAP_MINUTES)
    else:
        scan_from = until - timedelta(minutes=initial_lookback_minutes)

    token = secrets.token_hex(16)
    db.execute(
        "INSERT INTO runs VALUES (?,?,?,?,?,?,?,?)",
        (
            token,
            owner,
            iso(now),
            iso(heartbeat),
            iso(until),
            iso(scan_from),
            "running",
            None,
        ),
    )
    db.execute(
        "INSERT OR REPLACE INTO lease VALUES (1,?,?)",
        (token, now.timestamp() + LEASE_SECONDS),
    )
    db.commit()

    alert_required, alert_reasons = evaluate_alerts(meta, now)
    return {
        "status": "started",
        "token": token,
        "heartbeat_at": iso(heartbeat),
        "scan_from": iso(scan_from),
        "scan_until": iso(until),
        "scan_from_unix": unix_str(scan_from),
        "scan_until_unix": unix_str(until),
        "local_dates": local_date_range(scan_from, until, PACIFIC),
        "timezone": str(PACIFIC),
        "reclaimed_abandoned": reclaimed,
        "consecutive_failures": int(meta.get("consecutive_failures", "0") or 0),
        "alert_required": alert_required,
        "alert_reasons": alert_reasons,
    }


def require_lease(db, token, now=None):
    now = now.astimezone(timezone.utc) if now else datetime.now(timezone.utc)
    row = db.execute("SELECT * FROM lease WHERE token=?", (token,)).fetchone()
    if not row or row["expires"] <= now.timestamp():
        raise ValueError(
            "No live lease for this run. Stop writes and acquire a new run."
        )


def renew(db, token, now=None):
    now = now.astimezone(timezone.utc) if now else datetime.now(timezone.utc)
    db.execute("BEGIN IMMEDIATE")
    require_lease(db, token, now=now)
    new_expiry = now.timestamp() + LEASE_SECONDS
    db.execute("UPDATE lease SET expires=? WHERE token=?", (new_expiry, token))
    db.commit()
    return {
        "status": "renewed",
        "expires_at": iso(datetime.fromtimestamp(new_expiry, tz=timezone.utc)),
    }


_VERDICT_LOOKUP = {v.lower(): v for v in MR_VERDICTS if v not in ("failed", "pending")}
_HEADER_SHA_LABEL_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*\*)?(?:revision|exact\s+head\s+sha|head\s+sha|head_sha)(?:\*\*)?\s*:\s*(?:\*\*)?(.*)$",
    re.IGNORECASE,
)
_HEADER_VERDICT_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*\*)?verdict(?:\*\*)?\s*:\s*(?:\*\*)?(.+)$",
    re.IGNORECASE,
)
_HEADER_PROJECT_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*\*)?project(?:\*\*)?\s*:\s*(?:\*\*)?`?([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+)`?",
    re.IGNORECASE,
)
_GITLAB_URL_PROJECT_RE = re.compile(
    r"https?://[^/\s]+/([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+)/-/merge_requests/(\d+)"
)
_HEX_SHA_RE = re.compile(r"`?([0-9a-fA-F]{8,40})`?")


def _normalize_verdict(raw):
    if not raw:
        return None
    cleaned = re.sub(r"[`*]", "", raw).strip()
    cleaned = re.split(r"\s*[(\[|—–-]\s*", cleaned, maxsplit=1)[0].strip().lower()
    return _VERDICT_LOOKUP.get(cleaned)


def parse_review_report_metadata(path):
    """Extract head_sha, project, and verdict from the header of a Markdown review report."""
    p = Path(path)
    try:
        head_text = p.read_text(encoding="utf-8", errors="replace")[:4096]
        mtime_iso = iso(datetime.fromtimestamp(p.stat().st_mtime, tz=timezone.utc))
    except OSError:
        return None

    head_sha = None
    project = None
    verdict = None

    for idx, line in enumerate(head_text.splitlines()):
        if idx >= 45 or (idx > 0 and line.startswith("## ")):
            break
        lower = line.lower()
        if head_sha is None and not any(
            skip in lower for skip in ("previous", "prior", "delta", "since")
        ):
            m = _HEADER_SHA_LABEL_RE.match(line)
            if m:
                sha_m = _HEX_SHA_RE.search(m.group(1))
                if sha_m:
                    head_sha = sha_m.group(1).lower()
        if verdict is None:
            vm = _HEADER_VERDICT_RE.match(line)
            if vm:
                verdict = _normalize_verdict(vm.group(1))
        if project is None:
            pm = _HEADER_PROJECT_RE.match(line)
            if pm:
                project = pm.group(1)
            else:
                um = _GITLAB_URL_PROJECT_RE.search(line)
                if um:
                    project = um.group(1)

    return {
        "report_path": str(p),
        "head_sha": head_sha,
        "project": project,
        "verdict": verdict,
        "mtime": mtime_iso,
    }


def _sha_matches(candidate_sha, target_sha):
    if not candidate_sha or not target_sha:
        return False
    c = candidate_sha.lower().strip()
    t = target_sha.lower().strip()
    if c == t:
        return True
    shorter, longer = (c, t) if len(c) <= len(t) else (t, c)
    return len(shorter) >= 8 and longer.startswith(shorter)


def find_local_review_report(project, mr_iid, head_sha, reviews_dir=None):
    """Scan local Markdown review reports for an existing review of (project, mr_iid, head_sha)."""
    if reviews_dir == "":
        return None
    base = Path(DEFAULT_REVIEWS_DIR if reviews_dir is None else reviews_dir)
    if not base.is_dir():
        return None

    primary = base / f"MR-{mr_iid}-review.md"
    candidates = []
    seen = set()
    if primary.is_file():
        candidates.append(primary)
        seen.add(primary)
    extras = sorted(
        (
            p
            for p in list(base.glob(f"MR-{mr_iid}-*.md")) + list(base.glob(f"MR-{mr_iid}.md"))
            if p.is_file() and p not in seen
        ),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    candidates.extend(extras)

    for cand in candidates:
        meta = parse_review_report_metadata(cand)
        if not meta or not meta.get("head_sha"):
            continue
        if not _sha_matches(meta["head_sha"], head_sha):
            continue
        if meta.get("project") and project and meta["project"].lower() != project.lower():
            continue
        return meta
    return None


def ignore_mr(db, project, mr_iid, reason, now=None):
    now = now.astimezone(timezone.utc) if now else datetime.now(timezone.utc)
    now_iso = iso(now)
    clean_reason = sanitize_text(reason)
    db.execute("BEGIN IMMEDIATE")
    db.execute(
        """
        INSERT INTO mr_ignores (project, mr_iid, reason, ignored_at)
        VALUES (?,?,?,?)
        ON CONFLICT(project, mr_iid) DO UPDATE SET
            reason=excluded.reason,
            ignored_at=excluded.ignored_at
        """,
        (project, mr_iid, clean_reason, now_iso),
    )
    db.commit()
    return {
        "status": "ignored_mr",
        "project": project,
        "mr_iid": mr_iid,
        "reason": clean_reason,
        "ignored_at": now_iso,
    }


def unignore_mr(db, project, mr_iid):
    db.execute("BEGIN IMMEDIATE")
    cur = db.execute(
        "DELETE FROM mr_ignores WHERE project=? AND mr_iid=?",
        (project, mr_iid),
    )
    db.commit()
    return {
        "status": "unignored_mr",
        "project": project,
        "mr_iid": mr_iid,
        "removed": cur.rowcount > 0,
    }


def check_mr(db, project, mr_iid, head_sha, reviews_dir=None):
    exact = db.execute(
        """
        SELECT * FROM mr_reviews
        WHERE project=? AND mr_iid=? AND head_sha=?
        """,
        (project, mr_iid, head_sha),
    ).fetchone()
    latest = db.execute(
        """
        SELECT * FROM mr_reviews
        WHERE project=? AND mr_iid=?
        ORDER BY updated_at DESC
        LIMIT 1
        """,
        (project, mr_iid),
    ).fetchone()
    asks = db.execute(
        """
        SELECT channel, parent, status, reviewed_head_sha, link, report, draft_id, updated_at
        FROM slack_asks
        WHERE project=? AND mr_iid=?
        ORDER BY updated_at DESC
        """,
        (project, mr_iid),
    ).fetchall()
    ignored = db.execute(
        """
        SELECT project, mr_iid, reason, ignored_at
        FROM mr_ignores
        WHERE project=? AND mr_iid=?
        """,
        (project, mr_iid),
    ).fetchone()
    local_report = find_local_review_report(
        project, mr_iid, head_sha, reviews_dir=reviews_dir
    )
    exact_valid = exact is not None and exact["verdict"] not in ("pending", "failed")
    return {
        "project": project,
        "mr_iid": mr_iid,
        "head_sha": head_sha,
        "already_reviewed": exact_valid or (local_report is not None),
        "exact_review": dict(exact) if exact else None,
        "local_report": local_report,
        "latest_review": dict(latest) if latest else None,
        "head_changed": (
            latest is not None and latest["head_sha"] != head_sha
        ),
        "ignored": dict(ignored) if ignored else None,
        "linked_asks": [dict(r) for r in asks],
    }


_GITLAB_PRECHECK_QUERY = """query($project: ID!, $iid: String!) {
  project(fullPath: $project) {
    mergeRequest(iid: $iid) {
      iid
      title
      state
      draft
      webUrl
      author { username }
      diffRefs { headSha baseSha startSha }
      approved
      approvalsLeft
      approvedBy { nodes { username } }
      approvalState {
        rules {
          name
          type
          approved
          approvalsRequired
          approvedBy { nodes { username } }
          eligibleApprovers { username }
        }
      }
      reviewers {
        nodes {
          username
          mergeRequestInteraction {
            approved
            reviewState
          }
        }
      }
      notes(last: 50) {
        nodes {
          system
          body
          createdAt
          author { username }
        }
      }
    }
  }
}"""


def fetch_gitlab_mr_state(project, mr_iid, reviewer=DEFAULT_REVIEWER):
    """Fetch read-only live GitLab approval, reviewer, version, and note state via glab."""
    gql_out = subprocess.check_output(
        [
            "glab",
            "api",
            "graphql",
            "-f",
            f"query={_GITLAB_PRECHECK_QUERY}",
            "-f",
            f"project={project}",
            "-f",
            f"iid={mr_iid}",
        ],
        text=True,
    )
    gql_data = json.loads(gql_out)
    if gql_data.get("errors"):
        raise RuntimeError(f"GitLab GraphQL error: {gql_data['errors']}")
    proj = (gql_data.get("data") or {}).get("project")
    mr = (proj or {}).get("mergeRequest")
    if not mr:
        raise RuntimeError(f"MR {project}!{mr_iid} not found via GitLab GraphQL.")

    diff_refs = mr.get("diffRefs") or {}
    head_sha = diff_refs.get("headSha")
    base_sha = diff_refs.get("baseSha")

    # Fetch recent MR diff versions to get exact push timestamp for head_sha
    enc_project = urllib.parse.quote(project, safe="")
    head_pushed_at = None
    try:
        vers_out = subprocess.check_output(
            [
                "glab",
                "api",
                f"projects/{enc_project}/merge_requests/{mr_iid}/versions?per_page=10",
            ],
            text=True,
        )
        versions = json.loads(vers_out)
        if isinstance(versions, list) and versions:
            for v in versions:
                if head_sha and _sha_matches(v.get("head_commit_sha"), head_sha):
                    head_pushed_at = v.get("created_at")
                    break
            if head_pushed_at is None:
                head_pushed_at = versions[0].get("created_at")
    except (subprocess.SubprocessError, json.JSONDecodeError):
        head_pushed_at = None

    reviewer_l = reviewer.lower()
    reviewer_state = None
    for node in (mr.get("reviewers") or {}).get("nodes") or []:
        if (node.get("username") or "").lower() == reviewer_l:
            inter = node.get("mergeRequestInteraction") or {}
            reviewer_state = {
                "username": node.get("username"),
                "approved": bool(inter.get("approved")),
                "review_state": inter.get("reviewState"),
            }
            break

    approved_by = [
        n["username"]
        for n in ((mr.get("approvedBy") or {}).get("nodes") or [])
        if n.get("username")
    ]
    rules = []
    for r in ((mr.get("approvalState") or {}).get("rules") or []):
        rules.append(
            {
                "name": r.get("name"),
                "type": r.get("type"),
                "approved": bool(r.get("approved")),
                "approvals_required": r.get("approvalsRequired") or 0,
                "approved_by": [
                    u["username"]
                    for u in ((r.get("approvedBy") or {}).get("nodes") or [])
                    if u.get("username")
                ],
                "eligible_approvers": [
                    u["username"]
                    for u in (r.get("eligibleApprovers") or [])
                    if u.get("username")
                ],
            }
        )

    rerequest_re = re.compile(
        rf"requested review from[^\n]*@{re.escape(reviewer)}\b", re.IGNORECASE
    )
    approved_at = None
    unapproved_at = None
    last_comment_at = None
    last_rerequest_at = None
    for note in ((mr.get("notes") or {}).get("nodes") or []):
        created = note.get("createdAt")
        if not created:
            continue
        created_dt = parse_time_flexible(created)
        body = note.get("body") or ""
        note_author = ((note.get("author") or {}).get("username") or "").lower()
        is_sys = bool(note.get("system"))
        if is_sys:
            if note_author == reviewer_l:
                if re.search(r"\bunapproved this merge request\b", body, re.IGNORECASE):
                    if unapproved_at is None or created_dt > parse_time_flexible(unapproved_at):
                        unapproved_at = created
                elif re.search(r"\bapproved this merge request\b", body, re.IGNORECASE):
                    if approved_at is None or created_dt > parse_time_flexible(approved_at):
                        approved_at = created
            if rerequest_re.search(body):
                if last_rerequest_at is None or created_dt > parse_time_flexible(last_rerequest_at):
                    last_rerequest_at = created
        else:
            if note_author == reviewer_l:
                if last_comment_at is None or created_dt > parse_time_flexible(last_comment_at):
                    last_comment_at = created

    return {
        "project": project,
        "mr_iid": int(mr.get("iid") or mr_iid),
        "title": mr.get("title"),
        "state": (mr.get("state") or "").lower(),
        "draft": bool(mr.get("draft")),
        "web_url": mr.get("webUrl"),
        "author": (mr.get("author") or {}).get("username"),
        "head_sha": head_sha,
        "base_sha": base_sha,
        "head_pushed_at": head_pushed_at,
        "approved": bool(mr.get("approved")),
        "approvals_left": mr.get("approvalsLeft"),
        "approved_by": approved_by,
        "approval_rules": rules,
        "reviewer_state": reviewer_state,
        "reviewer_actions": {
            "approved_at": approved_at,
            "unapproved_at": unapproved_at,
            "last_comment_at": last_comment_at,
            "last_rerequest_at": last_rerequest_at,
        },
    }


def evaluate_mr_precheck(
    ledger_check,
    gitlab_state=None,
    reviewer=DEFAULT_REVIEWER,
    has_slack_ask=False,
    slack_ask_ts=None,
):
    """Decide whether to skip, reuse_report, or review an MR using ledger, disk reports, and GitLab state."""
    reviewer_l = reviewer.lower()
    slack_dt = parse_time_flexible(slack_ask_ts)
    effective_head_sha = (gitlab_state or {}).get("head_sha") or ledger_check["head_sha"]

    exact = ledger_check.get("exact_review")
    local_report = ledger_check.get("local_report")
    existing_review = None
    should_backfill_ledger = False
    if exact and exact.get("verdict") not in ("pending", "failed"):
        existing_review = {
            "source": "ledger",
            "skip_code": "already_reviewed_in_ledger",
            "head_sha": exact.get("head_sha"),
            "verdict": exact.get("verdict"),
            "report_path": exact.get("report_path"),
            "summary": exact.get("summary"),
            "reviewed_at": exact.get("reviewed_at"),
        }
    elif local_report:
        existing_review = {
            "source": "local_report",
            "skip_code": "already_reviewed_local_report",
            "head_sha": local_report.get("head_sha"),
            "verdict": local_report.get("verdict"),
            "report_path": local_report.get("report_path"),
            "summary": None,
            "reviewed_at": local_report.get("mtime"),
        }
        should_backfill_ledger = True

    actions = (gitlab_state or {}).get("reviewer_actions") or {}
    approved_at_dt = parse_time_flexible(actions.get("approved_at"))
    last_comment_dt = parse_time_flexible(actions.get("last_comment_at"))
    last_rerequest_dt = parse_time_flexible(actions.get("last_rerequest_at"))
    head_pushed_dt = parse_time_flexible((gitlab_state or {}).get("head_pushed_at"))

    def has_explicit_trigger_after(ref_dt):
        if last_rerequest_dt and (ref_dt is None or last_rerequest_dt > ref_dt):
            return True
        if has_slack_ask:
            if slack_dt is not None:
                return ref_dt is None or slack_dt > ref_dt
            return True
        return False

    def result(action, skip_reason, reason_detail):
        return {
            "project": ledger_check["project"],
            "mr_iid": ledger_check["mr_iid"],
            "head_sha": effective_head_sha,
            "action": action,
            "skip_reason": skip_reason,
            "reason_detail": reason_detail,
            "existing_review": existing_review,
            "should_backfill_ledger": should_backfill_ledger,
            "ledger": ledger_check,
            "gitlab": gitlab_state,
        }

    if gitlab_state:
        mr_state = (gitlab_state.get("state") or "").lower()
        if mr_state and mr_state != "opened":
            return result("skip", "mr_not_open", f"MR state is '{mr_state}'.")

        author = (gitlab_state.get("author") or "").lower()
        if author and author == reviewer_l:
            return result("skip", "reviewer_is_author", f"{reviewer} is the MR author.")

        if gitlab_state.get("draft") and not has_slack_ask:
            return result("skip", "mr_is_draft", "MR is a draft with no explicit Slack ask.")

        approved_by = [u.lower() for u in (gitlab_state.get("approved_by") or [])]
        r_state = gitlab_state.get("reviewer_state") or {}
        approved_by_reviewer = (
            (reviewer_l in approved_by)
            or bool(r_state.get("approved"))
            or ((r_state.get("review_state") or "").upper() == "APPROVED")
        )
        if approved_by_reviewer and not has_explicit_trigger_after(approved_at_dt):
            return result(
                "skip",
                "already_approved_by_reviewer",
                f"Already approved by {reviewer} with no subsequent Slack ask or GitLab re-review request.",
            )

    if existing_review:
        if has_slack_ask:
            return result(
                "reuse_report",
                existing_review["skip_code"],
                f"Revision {effective_head_sha[:8]} already reviewed ({existing_review['source']}); reuse existing report for Slack draft.",
            )
        return result(
            "skip",
            existing_review["skip_code"],
            f"Revision {effective_head_sha[:8]} already reviewed ({existing_review['source']}) and no Slack ask exists.",
        )

    if gitlab_state:
        rules = gitlab_state.get("approval_rules") or []
        unsatisfied_for_reviewer = [
            r
            for r in rules
            if not r.get("approved")
            and (r.get("approvals_required") or 0) > 0
            and (
                reviewer_l in [u.lower() for u in (r.get("eligible_approvers") or [])]
                or (r.get("type") or "").upper() == "ANY_APPROVER"
            )
        ]
        if (
            bool(gitlab_state.get("approved"))
            and gitlab_state.get("approvals_left") == 0
            and not unsatisfied_for_reviewer
            and not has_slack_ask
        ):
            approvers = ", ".join(gitlab_state.get("approved_by") or []) or "another reviewer"
            return result(
                "skip",
                "already_approved_by_others",
                f"MR already has all required approvals (approved by {approvers}, approvals_left=0) and no explicit Slack ask.",
            )

    ignored = ledger_check.get("ignored")
    if ignored:
        ignored_dt = parse_time_flexible(ignored.get("ignored_at"))
        if not has_explicit_trigger_after(ignored_dt):
            return result(
                "skip",
                "ignored_in_ledger",
                f"MR is marked ignored in ledger ({ignored.get('reason') or 'no reason'}).",
            )

    if (
        gitlab_state
        and last_comment_dt is not None
        and head_pushed_dt is not None
        and last_comment_dt >= head_pushed_dt
        and not has_explicit_trigger_after(last_comment_dt)
    ):
        return result(
            "skip",
            "reviewer_acted_on_head",
            f"{reviewer} already commented on GitLab on or after head {effective_head_sha[:8]} was pushed.",
        )

    return result(
        "review",
        None,
        f"No existing review or superseding approval/action found for {effective_head_sha[:8]}.",
    )


def precheck_mr(
    db,
    project,
    mr_iid,
    head_sha=None,
    reviewer=DEFAULT_REVIEWER,
    has_slack_ask=False,
    slack_ask_ts=None,
    reviews_dir=None,
    skip_gitlab=False,
    gitlab_fetcher=None,
    backfill_token=None,
    now=None,
):
    """Run the full pre-review gate combining GitLab live state, SQLite ledger, and local review reports."""
    gitlab_state = None
    if not skip_gitlab:
        fetcher = gitlab_fetcher or fetch_gitlab_mr_state
        gitlab_state = fetcher(project, mr_iid, reviewer=reviewer)

    effective_sha = head_sha or (gitlab_state or {}).get("head_sha")
    if not effective_sha:
        raise ValueError("head_sha is required when GitLab lookup is skipped or returns no headSha.")

    ledger_check = check_mr(db, project, mr_iid, effective_sha, reviews_dir=reviews_dir)
    decision = evaluate_mr_precheck(
        ledger_check,
        gitlab_state=gitlab_state,
        reviewer=reviewer,
        has_slack_ask=has_slack_ask,
        slack_ask_ts=slack_ask_ts,
    )

    if (
        backfill_token
        and decision["should_backfill_ledger"]
        and decision["existing_review"]
        and decision["existing_review"].get("verdict") in MR_VERDICTS
    ):
        ex = decision["existing_review"]
        record_mr(
            db,
            backfill_token,
            project,
            mr_iid,
            effective_sha,
            verdict=ex["verdict"],
            report_path=ex.get("report_path"),
            summary=f"Backfilled from existing local report {Path(ex['report_path']).name}.",
            base_sha=(gitlab_state or {}).get("base_sha"),
            title=(gitlab_state or {}).get("title"),
            author=(gitlab_state or {}).get("author"),
            web_url=(gitlab_state or {}).get("web_url"),
            now=now,
        )
        decision["backfilled_ledger"] = True
    else:
        decision["backfilled_ledger"] = False
    return decision


def record_mr(
    db,
    token,
    project,
    mr_iid,
    head_sha,
    verdict,
    report_path=None,
    summary=None,
    base_sha=None,
    title=None,
    author=None,
    web_url=None,
    now=None,
):
    if verdict not in MR_VERDICTS:
        raise ValueError(f"Unsupported verdict: {verdict}")
    now = now.astimezone(timezone.utc) if now else datetime.now(timezone.utc)
    now_iso = iso(now)
    clean_summary = sanitize_text(summary) if summary else None

    db.execute("BEGIN IMMEDIATE")
    require_lease(db, token, now=now)
    db.execute(
        """
        INSERT INTO mr_reviews (
            project, mr_iid, head_sha, base_sha, title, author, web_url,
            verdict, report_path, summary, reviewed_at, updated_at
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        ON CONFLICT(project, mr_iid, head_sha) DO UPDATE SET
            base_sha=COALESCE(excluded.base_sha, mr_reviews.base_sha),
            title=COALESCE(excluded.title, mr_reviews.title),
            author=COALESCE(excluded.author, mr_reviews.author),
            web_url=COALESCE(excluded.web_url, mr_reviews.web_url),
            verdict=excluded.verdict,
            report_path=COALESCE(excluded.report_path, mr_reviews.report_path),
            summary=COALESCE(excluded.summary, mr_reviews.summary),
            reviewed_at=excluded.reviewed_at,
            updated_at=excluded.updated_at
        """,
        (
            project,
            mr_iid,
            head_sha,
            base_sha,
            title,
            author,
            web_url,
            verdict,
            report_path,
            clean_summary,
            now_iso,
            now_iso,
        ),
    )
    db.commit()
    return {
        "status": "recorded_mr",
        "project": project,
        "mr_iid": mr_iid,
        "head_sha": head_sha,
        "verdict": verdict,
        "report_path": report_path,
    }


def record_ask(
    db,
    token,
    channel,
    parent,
    status,
    link,
    reason,
    project=None,
    mr_iid=None,
    head_sha=None,
    report=None,
    draft_id=None,
    last_message_ts=None,
    now=None,
):
    if status not in ASK_STATUSES:
        raise ValueError(f"Unsupported status: {status}")
    now = now.astimezone(timezone.utc) if now else datetime.now(timezone.utc)
    now_iso = iso(now)
    clean_reason = sanitize_text(reason)
    drafted_at = now_iso if status == "drafted" else None

    db.execute("BEGIN IMMEDIATE")
    require_lease(db, token, now=now)
    db.execute(
        """
        INSERT INTO slack_asks (
            channel, parent, project, mr_iid, reviewed_head_sha,
            status, link, reason, report, draft_id,
            last_message_ts, created_at, last_checked_at, last_drafted_at, updated_at
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        ON CONFLICT(channel, parent) DO UPDATE SET
            project=COALESCE(excluded.project, slack_asks.project),
            mr_iid=COALESCE(excluded.mr_iid, slack_asks.mr_iid),
            reviewed_head_sha=COALESCE(excluded.reviewed_head_sha, slack_asks.reviewed_head_sha),
            status=excluded.status,
            link=excluded.link,
            reason=excluded.reason,
            report=COALESCE(excluded.report, slack_asks.report),
            draft_id=COALESCE(excluded.draft_id, slack_asks.draft_id),
            last_message_ts=COALESCE(excluded.last_message_ts, slack_asks.last_message_ts),
            last_checked_at=excluded.last_checked_at,
            last_drafted_at=COALESCE(excluded.last_drafted_at, slack_asks.last_drafted_at),
            updated_at=excluded.updated_at
        """,
        (
            channel,
            parent,
            project,
            mr_iid,
            head_sha,
            status,
            link,
            clean_reason,
            report,
            draft_id,
            last_message_ts,
            now_iso,
            now_iso,
            drafted_at,
            now_iso,
        ),
    )
    db.commit()
    return {
        "status": "recorded_ask",
        "channel": channel,
        "parent": parent,
        "project": project,
        "mr_iid": mr_iid,
        "ask_status": status,
        "reason_len": len(clean_reason),
    }


def validate_complete_evidence(data):
    lanes = data.get("lanes")
    if not isinstance(lanes, dict):
        raise ValueError("Evidence must include a 'lanes' object.")

    for lane in CORE_LANES:
        item = lanes.get(lane)
        if not isinstance(item, dict):
            raise ValueError(f"Missing required lane evidence: {lane}")
        if not (
            item.get("complete") is True
            and item.get("pages_exhausted") is True
            and isinstance(item.get("queries"), list)
            and len(item.get("queries")) > 0
            and isinstance(item.get("validation"), str)
            and item.get("validation").strip()
        ):
            raise ValueError(
                f"Lane '{lane}' requires complete=true, pages_exhausted=true, non-empty queries, and validation."
            )

    for q in lanes["mentions"].get("queries", []):
        if isinstance(q, dict):
            args = q.get("args", q)
            if isinstance(args, dict):
                flt = str(args.get("filters", ""))
                kw = args.get("keywords")
                sq = args.get("search_query")
                if re.search(r"<@U[A-Z0-9]+>", flt) and not kw and not sq:
                    raise ValueError(
                        "Invalid mentions query: user mention must be in search_query or keywords, never bare in filters."
                    )

    if data.get("pending_reviewed") is not True:
        raise ValueError("Review actionable pending asks before advancing coverage.")


def prune(
    db,
    runs_dir=None,
    drafted_archive_days=DRAFTED_ARCHIVE_DAYS,
    run_retention_days=RUN_RETENTION_DAYS,
    now=None,
):
    now = now.astimezone(timezone.utc) if now else datetime.now(timezone.utc)
    draft_cutoff = iso(now - timedelta(days=drafted_archive_days))
    run_cutoff_ts = (now - timedelta(days=run_retention_days)).timestamp()

    cur = db.execute(
        """
        UPDATE slack_asks
        SET status='archived_stale', updated_at=?
        WHERE status='drafted' AND COALESCE(last_drafted_at, updated_at) < ?
        """,
        (iso(now), draft_cutoff),
    )
    archived_drafts = cur.rowcount

    deleted_files = 0
    if runs_dir and Path(runs_dir).is_dir():
        for entry in Path(runs_dir).iterdir():
            if entry.is_file() and entry.suffix == ".json":
                try:
                    if entry.stat().st_mtime < run_cutoff_ts:
                        entry.unlink()
                        deleted_files += 1
                except OSError:
                    pass
    return {"archived_drafts": archived_drafts, "deleted_run_files": deleted_files}


def finish(
    db,
    token,
    status,
    evidence,
    runs_dir=None,
    now=None,
    auto_archive=False,
    archive_fn=None,
):
    now = now.astimezone(timezone.utc) if now else datetime.now(timezone.utc)
    if not Path(evidence).is_file():
        raise ValueError("Write the local coverage evidence before finishing the run.")
    data = json.loads(Path(evidence).read_text())
    if status == "complete":
        validate_complete_evidence(data)

    db.execute("BEGIN IMMEDIATE")
    require_lease(db, token, now=now)
    run = db.execute("SELECT * FROM runs WHERE token=?", (token,)).fetchone()
    meta = dict(db.execute("SELECT key, value FROM meta").fetchall())

    if status == "complete":
        previous = meta.get("last_success")
        boundary = (
            max(parse_time(previous), parse_time(run["until_at"]))
            if previous
            else parse_time(run["until_at"])
        )
        db.execute(
            "INSERT OR REPLACE INTO meta VALUES ('last_success',?)", (iso(boundary),)
        )
        db.execute("INSERT OR REPLACE INTO meta VALUES ('consecutive_failures','0')")
        meta["last_success"] = iso(boundary)
        meta["consecutive_failures"] = "0"
    else:
        failures = int(meta.get("consecutive_failures", "0") or 0) + 1
        db.execute(
            "INSERT OR REPLACE INTO meta VALUES ('consecutive_failures',?)",
            (str(failures),),
        )
        meta["consecutive_failures"] = str(failures)

    db.execute(
        "UPDATE runs SET status=?, evidence=? WHERE token=?",
        (status, str(evidence), token),
    )
    db.execute("DELETE FROM lease WHERE token=?", (token,))
    pruned = prune(db, runs_dir=runs_dir, now=now)
    db.commit()

    alert_required, alert_reasons = evaluate_alerts(meta, now)
    result = {
        "status": status,
        "checkpoint_advanced": status == "complete",
        "last_success": meta.get("last_success"),
        "consecutive_failures": int(meta.get("consecutive_failures", "0") or 0),
        "alert_required": alert_required,
        "alert_reasons": alert_reasons,
        "pruned": pruned,
    }
    if auto_archive:
        if is_quiet_run(status, alert_required, data):
            arch = (archive_fn or archive_current_conversation)()
            result["conversation_archived"] = bool(arch.get("archived"))
            result["conversation_archive_detail"] = arch
        else:
            result["conversation_archived"] = False
    return result


def list_pending(db, include_all=False, status_filter=None, compact=False):
    if status_filter:
        rows = db.execute(
            "SELECT * FROM slack_asks WHERE status=? ORDER BY updated_at DESC",
            (status_filter,),
        ).fetchall()
    elif include_all:
        rows = db.execute(
            "SELECT * FROM slack_asks WHERE status NOT IN ('resolved', 'archived_stale') ORDER BY updated_at DESC"
        ).fetchall()
    else:
        placeholders = ",".join("?" for _ in ACTIONABLE_ASK_STATUSES)
        rows = db.execute(
            f"SELECT * FROM slack_asks WHERE status IN ({placeholders}) ORDER BY updated_at DESC",
            ACTIONABLE_ASK_STATUSES,
        ).fetchall()

    items = []
    for row in rows:
        items.append(
            {
                "channel": row["channel"],
                "parent": row["parent"],
                "project": row["project"],
                "mr_iid": row["mr_iid"],
                "reviewed_head_sha": row["reviewed_head_sha"],
                "status": row["status"],
                "link": row["link"],
                "reason": (
                    (row["reason"][:157] + "...")
                    if compact and row["reason"] and len(row["reason"]) > 160
                    else row["reason"]
                ),
                "report": row["report"],
                "draft_id": row["draft_id"],
                "last_message_ts": row["last_message_ts"],
                "updated_at": row["updated_at"],
            }
        )
    return items


def ledger_status(db, now=None):
    now = now.astimezone(timezone.utc) if now else datetime.now(timezone.utc)
    meta = dict(db.execute("SELECT key, value FROM meta").fetchall())
    lease = db.execute("SELECT * FROM lease").fetchone()
    ask_counts = {
        r["status"]: r["c"]
        for r in db.execute(
            "SELECT status, count(*) AS c FROM slack_asks GROUP BY status"
        )
    }
    mr_counts = {
        r["verdict"]: r["c"]
        for r in db.execute(
            "SELECT verdict, count(*) AS c FROM mr_reviews GROUP BY verdict"
        )
    }
    alert_required, alert_reasons = evaluate_alerts(meta, now)
    return {
        "meta": meta,
        "lease": (
            {
                "token": lease["token"],
                "expires_at": iso(
                    datetime.fromtimestamp(lease["expires"], tz=timezone.utc)
                ),
                "live": lease["expires"] > now.timestamp(),
            }
            if lease
            else None
        ),
        "ask_counts": ask_counts,
        "mr_review_counts": mr_counts,
        "alert_required": alert_required,
        "alert_reasons": alert_reasons,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=DEFAULT_DB)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init")

    begin = sub.add_parser("start")
    begin.add_argument("owner")
    begin.add_argument("at", nargs="?", default=None)
    begin.add_argument(
        "--initial-lookback-minutes",
        type=int,
        default=DEFAULT_INITIAL_LOOKBACK_MINUTES,
    )
    begin.add_argument(
        "--no-archive",
        action="store_true",
        help="Do not auto-archive the calling Antigravity conversation when busy.",
    )

    chk = sub.add_parser("check-mr")
    chk.add_argument("project")
    chk.add_argument("mr_iid", type=int)
    chk.add_argument("head_sha")
    chk.add_argument("--reviews-dir", default=None)

    pre = sub.add_parser("precheck-mr")
    pre.add_argument("project")
    pre.add_argument("mr_iid", type=int)
    pre.add_argument("--head-sha", default=None)
    pre.add_argument("--reviewer", default=DEFAULT_REVIEWER)
    pre.add_argument("--has-slack-ask", action="store_true")
    pre.add_argument("--slack-ask-ts", default=None)
    pre.add_argument("--reviews-dir", default=None)
    pre.add_argument("--skip-gitlab", action="store_true")
    pre.add_argument("--backfill-token", default=None)

    ign = sub.add_parser("ignore-mr")
    ign.add_argument("project")
    ign.add_argument("mr_iid", type=int)
    ign.add_argument("--reason", required=True)

    unign = sub.add_parser("unignore-mr")
    unign.add_argument("project")
    unign.add_argument("mr_iid", type=int)

    rec_mr = sub.add_parser("record-mr")
    rec_mr.add_argument("token")
    rec_mr.add_argument("project")
    rec_mr.add_argument("mr_iid", type=int)
    rec_mr.add_argument("head_sha")
    rec_mr.add_argument("--verdict", required=True, choices=MR_VERDICTS)
    rec_mr.add_argument("--report")
    rec_mr.add_argument("--summary")
    rec_mr.add_argument("--base-sha")
    rec_mr.add_argument("--title")
    rec_mr.add_argument("--author")
    rec_mr.add_argument("--web-url")

    rec_ask = sub.add_parser("record-ask")
    rec_ask.add_argument("token")
    rec_ask.add_argument("channel")
    rec_ask.add_argument("parent")
    rec_ask.add_argument("status", choices=ASK_STATUSES)
    rec_ask.add_argument("--link", required=True)
    rec_ask.add_argument("--reason", required=True)
    rec_ask.add_argument("--project")
    rec_ask.add_argument("--mr-iid", type=int)
    rec_ask.add_argument("--head-sha")
    rec_ask.add_argument("--report")
    rec_ask.add_argument("--draft-id")
    rec_ask.add_argument("--last-message-ts")

    end = sub.add_parser("finish")
    end.add_argument("token")
    end.add_argument("status", choices=("complete", "incomplete"))
    end.add_argument("--evidence", required=True)
    end.add_argument(
        "--no-archive",
        action="store_true",
        help="Do not auto-archive the calling Antigravity conversation on quiet runs.",
    )

    ren = sub.add_parser("renew")
    ren.add_argument("token")

    pend = sub.add_parser("pending")
    pend.add_argument("--all", action="store_true")
    pend.add_argument("--status", choices=ASK_STATUSES)
    pend.add_argument("--compact", action="store_true")

    prn = sub.add_parser("prune")
    prn.add_argument("--drafted-days", type=int, default=DRAFTED_ARCHIVE_DAYS)
    prn.add_argument("--run-days", type=int, default=RUN_RETENTION_DAYS)

    runs_cmd = sub.add_parser("runs")
    runs_cmd.add_argument("--limit", type=int, default=20)

    sub.add_parser("status")

    args = parser.parse_args()
    runs_dir = Path(args.db).parent / "runs"

    with connect(args.db) as db:
        if args.command == "init":
            runs_dir.mkdir(parents=True, exist_ok=True)
            result = {"status": "initialized", "db": str(Path(args.db).resolve())}
        elif args.command == "start":
            result = start(
                db,
                args.owner,
                args.at,
                initial_lookback_minutes=args.initial_lookback_minutes,
                auto_archive=not args.no_archive,
            )
        elif args.command == "check-mr":
            result = check_mr(
                db,
                args.project,
                args.mr_iid,
                args.head_sha,
                reviews_dir=args.reviews_dir,
            )
        elif args.command == "precheck-mr":
            result = precheck_mr(
                db,
                args.project,
                args.mr_iid,
                head_sha=args.head_sha,
                reviewer=args.reviewer,
                has_slack_ask=args.has_slack_ask,
                slack_ask_ts=args.slack_ask_ts,
                reviews_dir=args.reviews_dir,
                skip_gitlab=args.skip_gitlab,
                backfill_token=args.backfill_token,
            )
        elif args.command == "ignore-mr":
            result = ignore_mr(db, args.project, args.mr_iid, args.reason)
        elif args.command == "unignore-mr":
            result = unignore_mr(db, args.project, args.mr_iid)
        elif args.command == "record-mr":
            result = record_mr(
                db,
                args.token,
                args.project,
                args.mr_iid,
                args.head_sha,
                verdict=args.verdict,
                report_path=args.report,
                summary=args.summary,
                base_sha=args.base_sha,
                title=args.title,
                author=args.author,
                web_url=args.web_url,
            )
        elif args.command == "record-ask":
            result = record_ask(
                db,
                args.token,
                args.channel,
                args.parent,
                args.status,
                args.link,
                args.reason,
                project=args.project,
                mr_iid=args.mr_iid,
                head_sha=args.head_sha,
                report=args.report,
                draft_id=args.draft_id,
                last_message_ts=args.last_message_ts,
            )
        elif args.command == "finish":
            result = finish(
                db,
                args.token,
                args.status,
                args.evidence,
                runs_dir=runs_dir,
                auto_archive=not args.no_archive,
            )
        elif args.command == "renew":
            result = renew(db, args.token)
        elif args.command == "pending":
            result = list_pending(
                db,
                include_all=args.all,
                status_filter=args.status,
                compact=args.compact,
            )
        elif args.command == "prune":
            db.execute("BEGIN IMMEDIATE")
            result = prune(
                db,
                runs_dir=runs_dir,
                drafted_archive_days=args.drafted_days,
                run_retention_days=args.run_days,
            )
            db.commit()
        elif args.command == "runs":
            result = [
                dict(row)
                for row in db.execute(
                    "SELECT * FROM runs ORDER BY started_at DESC LIMIT ?",
                    (args.limit,),
                )
            ]
        else:
            result = ledger_status(db)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
