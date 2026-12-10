---
name: slack-triage-monitor
description: Run Kaushik's scheduled Slack reply-draft triage in Antigravity with incremental lookbacks, verified search lanes, active on-call group detection, and a shared SQLite ledger. Use for work-hours, off-hours, and weekend Slack monitors.
---

# Slack triage monitor

Read [the triage policy](references/triage-policy.md) completely before each run.
It owns investigation depth, Kaushik's voice, persistent Markdown reports, draft placement, and strict draft-only safety.
The runtime, discovery, and ledger rules below govern execution in Antigravity.

## Fresh-session execution

Each scheduled automation in Antigravity launches a brand-new conversation (`agentapi new-conversation`, never `--reuse-conversation`).
Do not rely on chat history for state or checkpoints — all cross-run continuity lives in the local SQLite ledger.
Read `kaushik-replies`, `review-mr`, and other source-specific skills only when a retained ask actually needs them.
Do not alter the `/Users/kaushik/Code/butler` checkout; for code investigations, resolve current remote `master` or the exact MR head SHA.
Allowed local writes are limited to the monitor ledger, compact run evidence JSON, and required Markdown reports. External writes remain attached Slack drafts only.

## Ledger and incremental window

Resolve the skill directory first and run its helper script (`<skill-dir>/scripts/state.py`).
The default shared ledger lives at `/Users/kaushik/.local/state/slack-triage/state.sqlite3` (override with `SLACK_TRIAGE_STATE_DIR` or `--db`).

1. Start the run and acquire the 15-minute lease:
   `python3 <skill-dir>/scripts/state.py start <schedule-id>`
   (Pass an explicit ISO timestamp only when backfilling; otherwise `start` uses current UTC time and always clamps `scan_until` to `max(heartbeat, now)`.)
2. If `status` is `"busy"`, stop immediately without scanning or advancing state.
3. Use the returned `token` for all later ledger calls (`renew`, `record`, `finish`).
4. The returned window is strictly incremental since the last pull:
   - Normal run: `last_success - 5 minutes` (covers Slack search indexing lag and automatically bridges overnight laptop sleep).
   - Clean ledger cold start: `scan_until - 2 hours` (configurable via `--initial-lookback-minutes`).
   - Do **not** expand normal runs to 24-hour or 7-day sweeps.
5. Renew the lease (`state.py renew <token>`) before long investigations and immediately before draft creation. Release it via `state.py finish` on both completion and failure.

## Verified discovery lanes (Antigravity)

Use the read-only `migrated-settings_slack` MCP server for discovery across every `America/Los_Angeles` calendar day in `local_dates` (1 day normally; 2 days only when crossing midnight PT). Exhaust all `cursor` pages for every query.

1. **`dm_and_mpim` (all 1:1 DMs, group DMs, and bot DMs):**
   Call `conversations_search_messages(search_query="to:me", filter_date_on=<day>, limit=100)`.
   `to:me` captures incoming 1:1 DMs, group DMs (both `#mpdm-*` and renamed group DMs), and bot DMs while excluding Kaushik's own sent messages.
   **Never** use `is:mpim` — Slack search ignores it.
2. **`mentions` (direct `@Kaushik` mentions):**
   Call `conversations_search_messages(search_query="<@U0A3Q93B1SM>", filter_date_on=<day>, limit=100)`.
   *(If ever running via the official Slack MCP's `slack_search_public_and_private`, pass `<@U0A3Q93B1SM>` in `keywords`, never bare inside `filters`.)*
3. **`participated_threads` (untagged replies in any thread Kaushik participated in):**
   Call `conversations_search_messages(filter_threads_only=true, filter_users_with="U0A3Q93B1SM", filter_date_on=<day>, limit=100)`.
   This surfaces untagged follow-ups in active or previously resolved threads regardless of when Kaushik last posted — no separate 7-day `from:` sweep is needed.
4. **`oncall_mentions` (active on-call rotations only):**
   Call `usergroups_me(action="list")`.
   Keep **only** usergroups whose handle or name indicates an on-call rotation (contains `oncall` or `on-call`, e.g., `@oncall-integrations` (`S0AN5F2G1L4`), `@primary-oncall` (`S09C4BSQJF9`)).
   Explicitly **exclude** team and broadcast usergroups (such as `@data-platform-team` (`S0CC5UHN8EB`) and `@epd` (`S0B162HRFRV`)).
   For each active on-call subteam ID, call `conversations_search_messages(search_query="<SUBTEAM_ID>", filter_date_on=<day>, limit=100)` using the bare subteam ID (avoids `subteam` tokenization noise).
   If Kaushik is not currently rotated into any on-call group, record `active_oncall_groups: []` and `queries: []` with zero search calls.
5. **`unreads_canary` (fast non-circular cross-check):**
   Call `conversations_unreads(channel_types="dm", include_messages=true, max_channels=20)` and `conversations_unreads(channel_types="group_dm", include_messages=true, max_channels=20)`.
   Compare any unread messages timestamped within `[scan_from, now]` against `dm_and_mpim` results and recover any indexing-lag omissions directly.
   **Never** enumerate and scrape all DM/group-DM histories via `conversations_history` on heartbeats, and **never** treat Slackbot (`USLACKBOT` / `D0A3500J79R`) as a coverage failure.

### Filtering, deduplication, and in-run arrivals

- Deduplicate candidates by `(channel_id, parent_ts)` (use `"main"` for unthreaded 1:1 DMs and group DMs).
- Filter timestamps locally after retrieval to `ts >= scan_from`.
- Include bot messages in discovery, then distinguish human asks routed by bots (e.g., Pylon/Scout/WALL-E escalations) from automated FYIs.
- If a qualifying ask arrives during the run (`ts > scan_until`) and you already read it, process and draft it now rather than deferring it; `state.py` keeps `last_success` anchored to `scan_until` so the next 5-minute overlap still re-verifies it safely.
- Separate **discovery coverage** from **investigation blockers** (pending MR reviews, missing external auth, or an existing attached draft). Downstream ask blockers must never prevent `finish complete` from advancing `last_success`.

## Backlog, priority budget, and idempotency

1. Load actionable asks only via `python3 <skill-dir>/scripts/state.py pending` (`open` and `blocked_existing_draft`).
2. Do **not** blindly re-read old `drafted` rows on every heartbeat. Only reopen a `drafted` conversation when discovery finds new activity in that thread or DM (`state.py` auto-archives untouched `drafted` rows after 14 days).
3. Triage and investigate in priority order so heavy reviews never starve DMs:
   - **Priority 1:** Direct human DMs, urgent incidents, active on-call escalations, and quick technical questions.
   - **Priority 2:** Active decisions, blockers, and untagged follow-ups in participated threads.
   - **Priority 3:** MR review requests — cap deep MR reviews at **2 per run**; record any remaining requests cleanly as `open` so the next 15-minute run picks them up.
4. Persist every qualifying conversation via:
   `python3 <skill-dir>/scripts/state.py record <token> <channel> <parent-or-main> <status> --link <Slack-link> --reason <concise-current-state> [--report <path>] [--draft-id <id>] [--last-message-ts <ts>]`
   - Statuses: `open`, `blocked_existing_draft`, `blocked_access`, `drafted`, `resolved`, `archived_stale`.
   - Always write a **concise current-state reason** (under 500 chars). **Never** append historical run-by-run logs into `reason`.
   - Do not store message bodies, credentials, customer payloads, or reasoning transcripts in the ledger.
5. Before creating a draft:
   - Complete the required persistent Markdown report first.
   - Re-read the exact destination thread/DM immediately beforehand.
   - Run `state.py renew <token>` immediately beforehand; if renewal fails, stop without drafting.
   - Create attached drafts **only** with the `slack-official` MCP server's `slack_send_message_draft` tool.
   - **NEVER** call `conversations_add_message`, `slack_send_message`, or `slack_schedule_message` — even if `slack_send_message_draft` is unavailable. If no attached-draft tool is connected, record the ask as `blocked_access` with the completed report path and surface the drafting blocker to Kaushik.
   - Respect `attached_draft_exists` as a hard stop: retain as `blocked_existing_draft` and never overwrite or send around it.

## Finishing and coverage evidence

Write a **concise** (<20 KB) run evidence JSON to `/Users/kaushik/.local/state/slack-triage/runs/<token>.json` (metadata, queries, counts, dispositions — no raw message bodies):

```json
{
  "token": "<token>",
  "schedule_id": "<schedule-id>",
  "scan_from": "<ISO>",
  "scan_until": "<ISO>",
  "lanes": {
    "dm_and_mpim": {"complete": true, "pages_exhausted": true, "queries": [{"search_query": "to:me", "filter_date_on": "YYYY-MM-DD"}], "hits": 0, "validation": "actual check"},
    "mentions": {"complete": true, "pages_exhausted": true, "queries": [{"search_query": "<@U0A3Q93B1SM>", "filter_date_on": "YYYY-MM-DD"}], "hits": 0, "validation": "actual check"},
    "participated_threads": {"complete": true, "pages_exhausted": true, "queries": [{"filter_threads_only": true, "filter_users_with": "U0A3Q93B1SM", "filter_date_on": "YYYY-MM-DD"}], "hits": 0, "validation": "actual check"},
    "unreads_canary": {"complete": true, "pages_exhausted": true, "queries": [{"channel_types": "dm"}, {"channel_types": "group_dm"}], "omissions_recovered": 0, "validation": "actual check"},
    "oncall_mentions": {"complete": true, "pages_exhausted": true, "active_oncall_groups": [], "queries": [], "hits": 0, "validation": "Not rotated into any on-call usergroup"}
  },
  "pending_reviewed": true,
  "new_drafts": [],
  "blockers": []
}
```

Then finalize the run:
- `python3 <skill-dir>/scripts/state.py finish <token> complete --evidence <path>` once all discovery lanes and actionable pending reviews succeeded.
- Use `incomplete` only when a discovery lane failed, pagination did not exhaust, or an unrecovered search omission occurred.

## Output and alerting

- **New drafts created:** Report each draft's Slack link, one-line reason, work completed, and clickable local Markdown report paths.
- **Health alerts (`alert_required: true`) or hard blockers (e.g., missing draft tool, 3+ consecutive failures, or >6h stale work-hours checkpoint):** Always surface a concise alert with the exact blocker and next step — never swallow systemic failures silently.
- **Healthy quiet run (`complete`, `alert_required: false`, no new drafts, no hard blockers):** Finish with a minimal one-line summary (or silence when running unattended). `state.py finish` automatically archives quiet conversations (and `state.py start` archives skipped `busy` conversations) so they do not clutter the Recent chats sidebar; runs with new drafts, blockers, alerts, or `incomplete` status stay unarchived. Never claim that an incomplete or failed scan found no messages.
