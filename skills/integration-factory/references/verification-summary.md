# Verification summary format

Use this format after raw-data or document verification.
Keep the machine assessments, findings, receipts, and evidence unchanged when updating presentation.

Present the review decision first. Then show fixes before merge, checks before release, the verification summary, and audit details.

## Review decision

Select one decision from the findings:

| Decision | Use when | Show |
| --- | --- | --- |
| **Needs work** | Confirmed discrepancies require a change. | The concrete issues to fix before merging. |
| **Check before releasing** | Material verification remains outstanding, without an established code fix. | The checks that need another verification before release. |
| **Approve with no issues** | No merge fix or additional release check remains within the reviewed scope. | The scope and supporting verification evidence. |

Confirmed discrepancies take priority when both fixes and release checks remain.
A completed execution does not establish successful verification.
Keep execution, confirmed discrepancies, and material coverage separate.
The review decision does not authorize deployment.

Use a prominent decision banner, labeled evidence counts, and a short **Check before release** list.
Use text labels with colors. Label the comparison count **Cases checked**.
This count does not establish that every comparison passed.
Give raw case data and document downloads separate results when both stages ran.
Keep preprocessing and indexing outside document verification scope.

Preserve the machine raw-data verdict: `fail` for confirmed gaps, `inconclusive` for unverified coverage, and `pass` otherwise.
The human decision applies reviewer-accepted materiality to those recorded facts. Keep accepted omissions in presentation provenance and machine evidence.
Do not present an incidental optional sample group as a release issue when the reviewer has accepted its omission.
Keep comparison scope, fresh verification, execution, and evidence-integrity checks required.
Keep material missing case types and populated resource coverage visible.

## Fixes before merge

List confirmed discrepancies and the changes they require.
State the stage, affected scope, count, and unit. Distinguish missing records, field occurrences, and distinct paths.
Keep unknown counts unknown. Do not invent an owner or proven cause.
Link to the existing findings and evidence where needed.
If no confirmed discrepancy exists, state that directly.

Accepted null or empty-value omissions are not reviewer findings.
Exclude them from human tables, issue counts, release checks, and the decision.
Keep their diagnostics in machine evidence. Keep unexpected populated-value loss visible.
Intentional scope exclusions are scope boundaries.

## Check before release

List only material checks that need more verification before release.
For each check, show **Cause** and **Verification needed**.
Use recorded facts to establish the cause. If the cause is unknown, say so.
State the evidence that closes the check. A wording change cannot close an evidence gap.
Do not imply that a saved-evidence replay verifies fresh connector output.

Combine sample-size and populated-resource limits when the same sampling change closes them.
Require representative case types and populated examples of the in-scope resources.
Report empty source collections as valid empty comparisons with unexercised populated behavior.
Do not infer organization-wide absence from an empty sample or label it missing data.
Reused cases provide regression evidence. A new seed does not make previously inspected cases independent.

## Verification summary

Use a compact **Check**, **Scope**, and **Result** table.
Report completed resyncs, compared cases, and populated resource records for raw-data verification.
For document verification, report reconciled file identities, sampled original-byte checks, and available rerun observations.
Attach each number to its population. Keep complete file-list reconciliation separate from sampled byte integrity.
Do not treat unchecked originals outside a standard byte sample as a new defect.
Do not present sample percentages as provider-wide completeness.

## Other details

Use disclosure blocks for long supporting details:

- Scope, intentional exclusions, independent selection, and sampling method.
- Material coverage limits and resource types without populated examples.
- Evidence links, hashes, revisions, and execution references.
- Recorded usage, accounting limits, and development validation.

Keep case values, filenames, credentials, reusable sessions, and raw source responses out of aggregate summaries.
Preserve the original verification time. Identify presentation updates separately from new verification.
For a replay, identify the frozen evidence, updated rules, and replay time.
Do not count historical requests, resyncs, or usage as new execution.
