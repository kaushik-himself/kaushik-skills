"""Shared local state, leases, and incremental checkpoints for Slack triage."""

import argparse
import json
import os
import re
import secrets
import sqlite3
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


DEFAULT_STATE_DIR = os.environ.get(
    "SLACK_TRIAGE_STATE_DIR",
    "/Users/kaushik/.local/state/slack-triage",
)
DEFAULT_DB = str(Path(DEFAULT_STATE_DIR) / "state.sqlite3")
PACIFIC = ZoneInfo("America/Los_Angeles")
LEASE_SECONDS = 900  # 15 minutes
OVERLAP_MINUTES = 5
DEFAULT_INITIAL_LOOKBACK_MINUTES = 120  # 2 hours
MAX_REASON_CHARS = 500
DRAFTED_ARCHIVE_DAYS = 14
RUN_RETENTION_DAYS = 14
ALERT_CONSECUTIVE_FAILURES = 3
ALERT_STALE_HOURS = 6

STATUSES = (
    "open",
    "blocked_existing_draft",
    "blocked_access",
    "drafted",
    "resolved",
    "archived_stale",
)
ACTIONABLE_STATUSES = ("open", "blocked_existing_draft")
CORE_LANES = ("dm_and_mpim", "mentions", "participated_threads", "unreads_canary")


def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def iso(value):
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def unix_str(value):
    return f"{value.astimezone(timezone.utc).timestamp():.3f}"


def sanitize_reason(reason):
    compact = re.sub(r"\s+", " ", (reason or "").strip())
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
        CREATE TABLE IF NOT EXISTS asks (
            channel TEXT,
            parent TEXT,
            status TEXT,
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
        """
    )
    return db


def is_quiet_run(status, alert_required, evidence_data):
    """Return True when a finished run needs no user attention in Recent chats."""
    if status != "complete" or alert_required:
        return False
    new_drafts = evidence_data.get("new_drafts") or []
    blockers = evidence_data.get("blockers") or []
    return len(new_drafts) == 0 and len(blockers) == 0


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
                "expires_at": iso(datetime.fromtimestamp(lease["expires"], tz=timezone.utc)),
            }
            if auto_archive:
                arch = (archive_fn or archive_current_conversation)()
                res["conversation_archived"] = bool(arch.get("archived"))
                res["conversation_archive_detail"] = arch
            return res
        # Reclaim expired lease and mark orphaned running entry as abandoned.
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
        scan_from = parse_time(meta["last_success"]) - timedelta(minutes=OVERLAP_MINUTES)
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
        raise ValueError("No live lease for this run. Stop writes and acquire a new run.")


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


def record(
    db,
    token,
    channel,
    parent,
    status,
    link,
    reason,
    report=None,
    draft_id=None,
    last_message_ts=None,
    now=None,
):
    if status not in STATUSES:
        raise ValueError(f"Unsupported status: {status}")
    now = now.astimezone(timezone.utc) if now else datetime.now(timezone.utc)
    now_iso = iso(now)
    clean_reason = sanitize_reason(reason)
    drafted_at = now_iso if status == "drafted" else None

    db.execute("BEGIN IMMEDIATE")
    require_lease(db, token, now=now)
    db.execute(
        """
        INSERT INTO asks (
            channel, parent, status, link, reason, report, draft_id,
            last_message_ts, created_at, last_checked_at, last_drafted_at, updated_at
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        ON CONFLICT(channel, parent) DO UPDATE SET
            status=excluded.status,
            link=excluded.link,
            reason=excluded.reason,
            report=COALESCE(excluded.report, asks.report),
            draft_id=COALESCE(excluded.draft_id, asks.draft_id),
            last_message_ts=COALESCE(excluded.last_message_ts, asks.last_message_ts),
            last_checked_at=excluded.last_checked_at,
            last_drafted_at=COALESCE(excluded.last_drafted_at, asks.last_drafted_at),
            updated_at=excluded.updated_at
        """,
        (
            channel,
            parent,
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
        "status": "recorded",
        "channel": channel,
        "parent": parent,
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

    # Guard against the silent-ignore bug where <@USER_ID> is put in `filters` instead of `keywords`/`search_query`.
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

    oncall = lanes.get("oncall_mentions")
    if not isinstance(oncall, dict):
        raise ValueError("Missing required lane evidence: oncall_mentions")
    active_groups = oncall.get("active_oncall_groups")
    if not (
        oncall.get("complete") is True
        and oncall.get("pages_exhausted") is True
        and isinstance(active_groups, list)
        and isinstance(oncall.get("queries"), list)
        and isinstance(oncall.get("validation"), str)
        and oncall.get("validation").strip()
    ):
        raise ValueError(
            "Lane 'oncall_mentions' requires complete=true, pages_exhausted=true, active_oncall_groups list, queries list, and validation."
        )
    if len(active_groups) > 0 and len(oncall["queries"]) == 0:
        raise ValueError(
            "Lane 'oncall_mentions' has active_oncall_groups but no queries recorded."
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
        UPDATE asks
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
        db.execute("INSERT OR REPLACE INTO meta VALUES ('last_success',?)", (iso(boundary),))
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
            "SELECT * FROM asks WHERE status=? ORDER BY updated_at DESC",
            (status_filter,),
        ).fetchall()
    elif include_all:
        rows = db.execute(
            "SELECT * FROM asks WHERE status NOT IN ('resolved', 'archived_stale') ORDER BY updated_at DESC"
        ).fetchall()
    else:
        placeholders = ",".join("?" for _ in ACTIONABLE_STATUSES)
        rows = db.execute(
            f"SELECT * FROM asks WHERE status IN ({placeholders}) ORDER BY updated_at DESC",
            ACTIONABLE_STATUSES,
        ).fetchall()

    items = []
    for row in rows:
        item = {
            "channel": row["channel"],
            "parent": row["parent"],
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
        items.append(item)
    return items


def ledger_status(db, now=None):
    now = now.astimezone(timezone.utc) if now else datetime.now(timezone.utc)
    meta = dict(db.execute("SELECT key, value FROM meta").fetchall())
    lease = db.execute("SELECT * FROM lease").fetchone()
    counts = {
        r["status"]: r["c"]
        for r in db.execute("SELECT status, count(*) AS c FROM asks GROUP BY status")
    }
    alert_required, alert_reasons = evaluate_alerts(meta, now)
    return {
        "meta": meta,
        "lease": (
            {
                "token": lease["token"],
                "expires_at": iso(datetime.fromtimestamp(lease["expires"], tz=timezone.utc)),
                "live": lease["expires"] > now.timestamp(),
            }
            if lease
            else None
        ),
        "ask_counts": counts,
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

    add = sub.add_parser("record")
    add.add_argument("token")
    add.add_argument("channel")
    add.add_argument("parent")
    add.add_argument("status", choices=STATUSES)
    add.add_argument("--link", required=True)
    add.add_argument("--reason", required=True)
    add.add_argument("--report")
    add.add_argument("--draft-id")
    add.add_argument("--last-message-ts")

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
    pend.add_argument("--status", choices=STATUSES)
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
        elif args.command == "record":
            result = record(
                db,
                args.token,
                args.channel,
                args.parent,
                args.status,
                args.link,
                args.reason,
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
