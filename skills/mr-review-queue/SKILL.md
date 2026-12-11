---
name: mr-review-queue
description: Run Kaushik's scheduled Pre-computed MR Review Queue in Antigravity. Incrementally discovers GitLab MR review asks across Slack and GitLab reviewer assignments, pre-runs read-only MR reviews in parallel subagents, writes persistent Markdown reports, and creates attached Slack reply drafts in Kaushik's voice.
---

# Pre-computed MR Review Queue

Own all GitLab MR review requests for Kaushik (`U0A3Q93B1SM` on Slack, `k15n` on GitLab) so `slack-triage-monitor` stays fast for DMs, incidents, and non-MR discussions.

## Hard safety rules

1. **Strictly read-only on GitLab and local checkouts:**
   - **Never** post GitLab comments, draft notes, approvals, emoji reactions, labels, or status changes.
   - **Never** modify `/Users/kaushik/Code/butler`'s active checkout, branch, or working tree. Use `git show <sha>:<path>`, `git diff <base>...<head>`, or isolated temporary worktrees (cleaned up after checks) as required by `review-mr`.
2. **Strictly draft-only on Slack:**
   - Create attached drafts **only** via `slack-official`'s `slack_send_message_draft`.
   - **Never** call `conversations_add_message`, `slack_send_message`, or `slack_schedule_message` — even if `slack_send_message_draft` is unavailable.
   - Respect `attached_draft_exists` as a hard stop: record as `blocked_existing_draft` and never overwrite or send around it.
   - Only create Slack drafts for MRs that have an actual Slack review ask. MRs discovered solely via GitLab reviewer assignment receive a persistent Markdown review report only (no unsolicited Slack draft).
3. **Allowed local writes:**
   - Ledger and run evidence under `/Users/kaushik/.local/state/mr-review-queue/`.
   - Persistent Markdown review reports under `/Users/kaushik/Code/.claude/code-reviews/MR-<iid>-review.md`.

## Fresh-session execution and ledger

Each scheduled run launches a brand-new conversation (`agentapi new-conversation`, never `--reuse-conversation`). All cross-run continuity lives in `/Users/kaushik/.local/state/mr-review-queue/state.sqlite3`.

Resolve `<skill-dir>` (`/Users/kaushik/.gemini/config/skills/mr-review-queue`) and run `<skill-dir>/scripts/state.py`:

1. Acquire the 20-minute lease and incremental scan window:
   `python3 <skill-dir>/scripts/state.py start mr-review-queue`
2. If `status` is `"busy"`, stop immediately without scanning or advancing state.
3. Use the returned `token` for all subsequent ledger calls (`renew`, `record-mr`, `record-ask`, `finish`).
4. Load actionable pending asks via `python3 <skill-dir>/scripts/state.py pending` (`open` and `blocked_existing_draft`).
5. Renew the lease (`state.py renew <token>`) before launching parallel review subagents and immediately before creating Slack drafts. Always release via `state.py finish` on completion or failure.

## Discovery lanes

Execute all 6 lanes across every `America/Los_Angeles` calendar day in `local_dates`, exhausting pagination (`cursor` / `page`) for every query:

1. **`dm_and_mpim`:**
   `migrated-settings_slack/conversations_search_messages(search_query="to:me", filter_date_on=<day>, limit=100)`
2. **`mentions`:**
   `migrated-settings_slack/conversations_search_messages(search_query="<@U0A3Q93B1SM>", filter_date_on=<day>, limit=100)`
3. **`participated_threads`:**
   `migrated-settings_slack/conversations_search_messages(filter_threads_only=true, filter_users_with="U0A3Q93B1SM", filter_date_on=<day>, limit=100)`
4. **`review_channels`:**
   Inspect `#review-asks` (`C0CCC4VV9J4`) via `migrated-settings_slack/conversations_history(channel_id="C0CCC4VV9J4", limit="50")` (note `limit` is a string; also call `conversations_replies` for threads with recent activity) filtered to `ts >= scan_from`. Keep asks directed to Kaushik (direct mention, explicit reviewer ask, or clear ownership).
5. **`unreads_canary`:**
   `migrated-settings_slack/conversations_unreads(channel_types="dm", include_messages=true, max_channels=20)` and `conversations_unreads(channel_types="group_dm", include_messages=true, max_channels=20)`. Recover any DM/group-DM indexing-lag omissions in `[scan_from, now]`. Ignore Slackbot (`USLACKBOT` / `D0A3500J79R`).
6. **`gitlab_reviewer_assignments`:**
   Query open non-draft MRs updated in the incremental window where Kaushik (`k15n`) is assigned as a reviewer:
   `glab api "merge_requests?scope=all&state=opened&wip=no&reviewer_username=k15n&updated_after=<scan_from>&order_by=updated_at&sort=desc&per_page=50"`
   (Follow pagination if 50 results are returned.) Every candidate MR must pass the pre-review gate (`state.py precheck-mr`) before queueing a review.

## Qualification and deduplication

1. From the Slack lanes, keep **only** messages that request an MR review from Kaushik (containing a GitLab MR URL or `!iid` reference and asking for review/approval/re-review). Ignore non-MR discussions (owned by `slack-triage-monitor`), casual FYI MR links, already-resolved asks, and asks already substantively answered by Kaushik.
2. Deduplicate Slack asks by `(channel_id, parent_ts)` (use `"main"` for unthreaded 1:1 DMs and group DMs). Read the full thread or surrounding DM context to confirm the ask is still open.
3. For every candidate MR (from Slack or `gitlab_reviewer_assignments`), run the unified read-only **pre-review gate** before starting any review:
   `python3 <skill-dir>/scripts/state.py precheck-mr <project> <mr_iid> --backfill-token <token>`
   (Add `--has-slack-ask --slack-ask-ts <slack_ts>` whenever an open, unanswered Slack ask exists for this MR.)

   `precheck-mr` queries live GitLab approval/reviewer/version/note state, the SQLite ledger, and existing local review reports under `/Users/kaushik/Code/.claude/code-reviews/MR-<iid>*.md`, enforcing these gates in order:
   - **`mr_not_open` / `reviewer_is_author` / `mr_is_draft`:** Skip `merged`/`closed` MRs, MRs authored by `k15n`, and drafts without an explicit Slack ask. (If a linked open Slack ask points to a `merged`/`closed` MR, mark the ask `resolved`.)
   - **`already_approved_by_reviewer`:** Skip MRs already approved by `k15n` — **even if new commits were pushed** — unless an explicit re-review trigger arrived *after* `k15n`'s approval (a newer Slack ask or a GitLab `"requested review from @k15n"` system note).
   - **`already_reviewed_in_ledger` / `already_reviewed_local_report`:** Never re-review an unchanged `head_sha` that already has a review in SQLite **or** on disk at `/Users/kaushik/Code/.claude/code-reviews/MR-<iid>*.md` (matching reports on disk are backfilled into SQLite automatically when `--backfill-token` is passed).
   - **`already_approved_by_others`:** Skip MRs where all required approvals are already satisfied (`approved: true`, `approvals_left: 0`, and no unsatisfied CODEOWNERS/approval rule requires `k15n`) unless an explicit Slack ask targets Kaushik.
   - **`ignored_in_ledger`:** Skip MRs explicitly muted via `state.py ignore-mr <project> <mr_iid> --reason "..."` unless a newer Slack ask or GitLab re-review request arrives after `ignored_at`.
   - **`reviewer_acted_on_head`:** Skip MRs where `k15n` already posted a GitLab review comment on or after `head_sha` was pushed, unless a newer Slack ask or GitLab re-review request arrived after that comment.

4. Act strictly on the `action` returned by `precheck-mr`:
   - **`action: "skip"`:** Do **not** run `review-mr` and do not create a Slack draft.
   - **`action: "reuse_report"`:** Do **not** run `review-mr`; reuse `existing_review.report_path` and proceed directly to Slack draft creation for the undrafted Slack ask.
   - **`action: "review"`:** Queue the MR for a `review-mr` subagent.

## Parallel pre-computed MR reviews

1. Prioritize MRs with an active Slack DM or direct `@mention` ask ahead of `#review-asks` and GitLab-only reviewer assignments.
2. Cap parallel reviews at **4 MRs per run** so runs complete comfortably within the lease. Record any remaining Slack asks as `open` so the next 30-minute run picks them up.
3. Renew the lease (`state.py renew <token>`), then spawn one `self` subagent per queued MR in parallel via `invoke_subagent`:
   - Role: e.g. `MR !<iid> Reviewer`
   - Prompt must instruct the subagent to:
     - Read `/Users/kaushik/.gemini/config/skills/review-mr/SKILL.md` completely and follow every step.
     - Review exact `(project, mr_iid, head_sha)` strictly read-only (never post comments, draft notes, approvals, or modify `/Users/kaushik/Code/butler`).
     - Write the full Markdown review report to `/Users/kaushik/Code/.claude/code-reviews/MR-<iid>-review.md`, including MR title, author, source/target branches, reviewed date, exact `head_sha` and `base_sha`, verdict, confidence, summary, findings (`F1`, `F2`, ...), checks performed table, existing discussions, and limitations.
     - Return the exact `verdict`, `confidence`, top findings (with blocking status), `report_path`, and a concise `<400`-char summary.
4. After subagents complete, record every reviewed MR in the ledger:
   `python3 <skill-dir>/scripts/state.py record-mr <token> <project> <mr_iid> <head_sha> --verdict "<verdict>" --report "<report_path>" --summary "<concise-summary>" --base-sha "<base_sha>" --title "<title>" --author "<author>" --web-url "<web_url>"`

## Slack reply drafts (Kaushik's voice)

Only create a Slack draft when a qualifying Slack ask exists for the MR.

1. Read `/Users/kaushik/.gemini/config/skills/kaushik-replies/SKILL.md` before drafting (or delegate drafting to the `kaushik-replies` subagent with the thread context, recent Kaushik messages, and review findings).
2. Voice rules:
   - Never use em dashes.
   - Lead with the review outcome and concrete blocking findings or next question.
   - Omit SHAs, test counts, CI recaps, and investigation narration unless they change the author's next step.
   - Do not invent commitments, follow-up promises ("I'll check later"), or approval emojis.
3. Draft placement:
   - **Channel messages (including `#review-asks`):** always attach as a thread reply anchored to the original parent message's `thread_ts` (even if no thread exists yet).
   - **1:1 DMs and group DMs:** attach to the main DM conversation (omit `thread_ts`, per Kaushik's preference in `kaushik-replies`, unless explicitly requested).
4. Immediately before calling `slack-official/slack_send_message_draft`:
   - Confirm `/Users/kaushik/Code/.claude/code-reviews/MR-<iid>-review.md` exists and reflects the reviewed `head_sha`.
   - Re-read the exact Slack thread/DM to verify it is still open and unanswered.
   - Run `state.py renew <token>`. If renewal fails, stop without drafting.
5. Record the ask outcome via `state.py record-ask`:
   - `drafted` with `--draft-id`, `--project`, `--mr-iid`, `--head-sha`, `--report`, `--last-message-ts`.
   - `blocked_existing_draft` if Slack reports an existing draft.
   - `blocked_access` if `slack_send_message_draft` is unavailable (never fall back to sending).

## Finishing, coverage evidence, and output

Write a concise (<20 KB) run evidence JSON to `/Users/kaushik/.local/state/mr-review-queue/runs/<token>.json`:

```json
{
  "token": "<token>",
  "schedule_id": "mr-review-queue",
  "scan_from": "<ISO>",
  "scan_until": "<ISO>",
  "lanes": {
    "dm_and_mpim": {"complete": true, "pages_exhausted": true, "queries": [{"search_query": "to:me", "filter_date_on": "YYYY-MM-DD"}], "hits": 0, "validation": "actual check"},
    "mentions": {"complete": true, "pages_exhausted": true, "queries": [{"search_query": "<@U0A3Q93B1SM>", "filter_date_on": "YYYY-MM-DD"}], "hits": 0, "validation": "actual check"},
    "participated_threads": {"complete": true, "pages_exhausted": true, "queries": [{"filter_threads_only": true, "filter_users_with": "U0A3Q93B1SM", "filter_date_on": "YYYY-MM-DD"}], "hits": 0, "validation": "actual check"},
    "review_channels": {"complete": true, "pages_exhausted": true, "queries": [{"channel": "C0CCC4VV9J4"}], "hits": 0, "validation": "actual check"},
    "unreads_canary": {"complete": true, "pages_exhausted": true, "queries": [{"channel_types": "dm"}, {"channel_types": "group_dm"}], "omissions_recovered": 0, "validation": "actual check"},
    "gitlab_reviewer_assignments": {"complete": true, "pages_exhausted": true, "queries": [{"reviewer_username": "k15n", "state": "opened"}], "hits": 0, "validation": "actual check"}
  },
  "pending_reviewed": true,
  "reviews_completed": [],
  "new_drafts": [],
  "blockers": []
}
```

Finalize the run:
`python3 <skill-dir>/scripts/state.py finish <token> complete --evidence /Users/kaushik/.local/state/mr-review-queue/runs/<token>.json`
(Use `incomplete` only when a discovery lane failed, pagination did not exhaust, or an unrecovered omission occurred.)

### Output and alerting

- **New reviews or drafts created:** List each MR (`!<iid>`, title, verdict, `head_sha`), clickable local report link (`/Users/kaushik/Code/.claude/code-reviews/MR-<iid>-review.md`), and attached Slack draft link (if any).
- **Health alerts (`alert_required: true`) or hard blockers:** Surface a concise alert with the exact blocker and next step.
- **Healthy quiet run (`complete`, `alert_required: false`, no new reviews, no new drafts, no hard blockers):** Finish with a minimal one-line summary. `state.py finish` automatically archives quiet conversations (and `state.py start` archives skipped `busy` conversations) so they do not clutter the Recent chats sidebar; runs with new reviews, new drafts, blockers, alerts, or `incomplete` status stay unarchived.
