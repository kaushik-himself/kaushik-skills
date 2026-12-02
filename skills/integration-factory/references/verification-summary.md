# Verification summary format

Use this format for the factory completion summary after raw-data or document verification.
Keep the existing machine-readable assessments, findings, receipts, and evidence unchanged when updating presentation.

Render these sections in this order:

1. Full verification status.
2. Key gaps.
3. Verification summary.
4. Other details.

## Full verification status

Lead with the overall verification result. A completed execution does not establish successful verification.
Show execution, confirmed findings, and coverage as separate facts.
Give raw case data and document downloads their own status when both stages ran.

Use these status descriptions as applicable:

- **Gaps found:** the report contains confirmed discrepancies.
- **Coverage incomplete:** required checks or population groups remain unverified.
- **No gaps found in checked scope:** the completed checks found no discrepancy.
- **Verified within selected scope:** required checks passed for the declared scope.
- **Execution incomplete:** the requested run did not finish.
- **Unknown:** the source assessment does not establish a result.

Combine findings and coverage when both apply. Do not replace either fact with a generic completion label.
Preserve the raw-data verdict: `fail` for confirmed gaps, `inconclusive` for unverified coverage, and `pass` otherwise.
Keep document preprocessing and indexing explicitly outside verification scope.
Do not treat the unchecked originals outside a standard byte sample as a newly discovered defect.

Example:

| Area | Status |
| --- | --- |
| Overall | Gaps found. Coverage incomplete. |
| Execution | Completed |
| Raw case data | Gaps found. Coverage incomplete. |
| Document downloads | No gaps found in checked scope. Coverage incomplete. |
| Preprocessing and indexing | Outside verification scope |

## Key gaps

List confirmed discrepancies first. Then list the most important unverified coverage.
State the affected stage, count, unit, and scope. Distinguish field occurrences, distinct paths, and missing records.
Keep unknown counts unknown. Do not invent an owner, cause, closure action, or severity.
Link to existing findings or evidence when the reader needs more detail.
If no confirmed gaps exist, say so. Keep remaining coverage limits visible.

## Verification summary

Use a compact table with **Check**, **Scope**, and **Result** columns.
Report the completed resyncs, reconciled file identities, sampled original-byte checks, and rerun observations when available.
Attach each number to its population. Keep file-list reconciliation separate from sampled byte integrity.
For example, write “40 files reconciled” and “15 of 15 sampled originals matched.”
Do not combine those counts into a single verification total.

## Other details

Put supporting information after the verification summary:

- Scope, exclusions, independent selection, and sampling method.
- Representation diagnostics and intentional exclusions, with counts separate from confirmed missing data.
- Remaining coverage limits, including empty-only sections and incomplete field mappings.
- Evidence links, artifact hashes, revisions, and execution references.
- Recorded usage and accounting limits.
- Validation results and retained development artifacts.

Keep this information available without crowding the opening result.
Use descriptive disclosure blocks in HTML for long audit details.
Keep case values, filenames, credentials, reusable sessions, and raw source responses out of the aggregate summary.
Preserve the original verification time. Identify a formatting update separately from a new verification run.
For a retrospective replay, retain the original assessment and identify the new rules, replay time, and frozen evidence.
Explain which findings changed classification. Do not count historical requests, resyncs, or usage as new execution.
