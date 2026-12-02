---
name: slack-triage-monitor
description: Run Kaushik's scheduled Slack reply-draft triage with fresh workers, verified search coverage, and a shared unresolved-ask ledger. Use for the work-hours, off-hours, and weekend Slack monitors.
---

# Slack triage monitor

Read [the triage policy](references/triage-policy.md) completely before each worker run.
It preserves the user's investigation, voice, report, placement, and draft-only rules.
The coverage and state rules below replace its old chat-local checkpoint approach.

## Controller and worker

The scheduled thread is a lightweight controller. Spawn one fresh subagent for each heartbeat.
Use no inherited conversation history. Supply the automation ID, heartbeat time, this skill path, and the state directory.
Do not reuse a previous worker. Do not run the investigation in the controller.
Wait for the worker's result. Keep only coverage status, new draft links, report paths, and blockers.
If subagents are unavailable, report the execution blocker. Do not advance coverage or silently fall back to the controller.

The worker reads applicable Slack search, Slack messaging, Kaushik reply, and source-specific skills itself.
Do not alter the Butler checkout. Read-only workers need no worktree.
The worker may update the local monitor ledger and required reports. External writes remain attached Slack drafts only.
For code investigations, resolve the current remote master or exact MR revision. Do not assume the local checkout contains current code.

## Reliable coverage

Resolve Slack identity and timezone on every run.
Use the shared ledger at `/Users/kaushik/.codex/automation-state/slack-triage/state.sqlite3`.
Run `python3 /Users/kaushik/.codex/skills/slack-triage-monitor/scripts/state.py start <automation-id> <heartbeat-ISO>`.
If another run holds the lease, stop without claiming a successful scan.
Use the returned run token for all later ledger commands.
Renew the lease during long investigations. Release it on completion or failure.

Search all IMs, all group DMs, and direct channel/thread mentions as separate lanes.
Use explicit `on:YYYY-MM-DD` searches for every local calendar day touched by the returned coverage interval.
Include bot messages in discovery, then distinguish human asks routed by bots from automated notifications.
Keep all search pages. Deduplicate by channel and original parent timestamp, not by keyword or message text.
Filter timestamps locally only after retrieval. Keep asks that arrived during the run for the next overlap.

Do not combine a current-day `after:YYYY-MM-DD` filter with the Unix checkpoint.
On November 4, that filter returned zero while `on:2026-11-04` returned known mentions.
Unix `after` with an older date filter worked in the audit. The calendar boundary was the demonstrated fault.
Prefer explicit day searches so this ambiguity cannot hide current-day messages.

Every run covers at least the prior 24 hours, even when a cursor exists.
The first run and one run per local day sweep the prior seven days.
Use two hours of overlap when recovering older incomplete coverage.
Before accepting an empty lane, cross-check recent conversation history or a known message in that exact interval.
Record queries, dates, counts, page exhaustion, and any canary comparison in the run evidence.
If independent checks find omitted in-window messages, mark coverage incomplete and use history to recover that lane.
Do not advance the checkpoint when any lane, pagination, or required verification remains incomplete.

## Ownership beyond literal mentions

Revisit pending ledger conversations on every run, even without a fresh mention.
Once daily, search the last seven days of Kaushik's substantive sent messages for explicit ownership.
Examples include accepting an investigation or saying “Let me check.” Read the full conversation before retaining it.
For an accepted ask, inspect later replies without requiring another tag.
Do not monitor all untagged channel chatter or infer ownership from a CC alone.
An acknowledgement does not resolve an accepted investigation. A substantive answer or confirmed fix can.
Record links to known manual investigations in Codex history when available. Do not treat them as permission to mutate Slack.

## Durable decisions and idempotency

Use `state.py pending` to load open, blocked, and drafted asks.
Record each qualifying conversation before beginning a long investigation:
`state.py record <token> <channel> <parent-or-main> <status> --link <Slack-link> --reason <short-reason>`.
Statuses are `open`, `blocked_existing_draft`, `blocked_access`, `drafted`, and `resolved`.
Use `--report` for the persistent report and `--draft-id` when Slack supplies one.
Do not store message bodies, credential values, customer payloads, or reasoning transcripts in the ledger.
Record excluded candidates and their evidence-based disposition in run evidence, not as invented resolutions.

Search prior reports and legacy monitor history when checking an older ask.
An old report or draft receipt proves neither current draft presence nor ask resolution.
Reread the exact destination immediately before creating an attached draft.
Run `state.py renew <token>` immediately before draft creation. If renewal fails, stop without creating the draft.
Slack's `attached_draft_exists` result is the final guard. Never overwrite, send, or schedule around it.
Retain the ask as `blocked_existing_draft` and retry after the existing draft clears.
An existing draft in a channel must not permanently hide distinct asks in that channel.
For `drafted` entries, reread the destination and preserve the receipt. Do not recreate the same reply blindly.

Complete the required report before draft creation.
Call `state.py finish <token> complete --evidence <local-run-evidence>` only after coverage checks and durable dispositions.
Use `incomplete` for failed searches or unfinished discovery. Save pending asks before releasing the lease.
The shared ledger coordinates all three schedules. Never use `functions.store` or chat memory as the authoritative checkpoint.

## Output

Return a concise result to the controller, including coverage status and unresolved blockers.
When the worker creates a draft, include its Slack link, reply reason, work completed, and all report paths.
Without a new draft, keep the user-facing task silent unless the scheduler requires a structured status response.
Do not claim that failed or incomplete discovery found no messages.

## Coverage evidence format

Write run evidence to `/Users/kaushik/.codex/automation-state/slack-triage/runs/<token>.json`.
The helper requires all three lane records before it accepts success:

```json
{
  "lanes": {
    "im": {"complete": true, "pages_exhausted": true, "queries": ["actual query"], "validation": "actual independent check"},
    "mpim": {"complete": true, "pages_exhausted": true, "queries": ["actual query"], "validation": "actual independent check"},
    "mentions": {"complete": true, "pages_exhausted": true, "queries": ["actual query"], "validation": "actual independent check"}
  },
  "pending_reviewed": true,
  "ownership_sweep_complete": true
}
```

Add counts, candidate dispositions, scan boundaries, and verification links without copying message bodies.
Set booleans from work actually completed. A nonempty validation string alone does not establish real coverage.
Use incomplete status if a lane, backlog review, or required daily ownership sweep remains unfinished.
