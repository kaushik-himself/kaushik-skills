# Continue raw case-data verification

Use this loop after raw-case verification or a preflight failure prevents a report.
The factory agent dispatches existing stages without a background runner or separate connector executor.
For raw-case verification, build-and-verify, or repair requests, execute authorized actions. Do not stop after writing a repair plan.
For an audit-only request, execute authorized read-only evidence collection and verification. Do not edit code or start repair jobs.
Use `routing_check` only for offline skill evaluation. It does not execute stages or establish integration readiness.

## Retain and route

Save the original report, preflight errors, input hashes, scope, inspection history, and cumulative usage before dispatch.
Use a fresh private `continuation.json` that follows [the continuation schema](case-data-continuation.schema.json).
On resume, read the latest continuation and receipts before initializing plans or dispatching stages.
Keep case IDs, values, response bodies, and sessions outside aggregate handoffs and Git. Reference restricted evidence instead.
Read structured findings, coverage limits, and execution errors together. A verdict or presentation decision alone cannot select a stage.
Diagnostic code audits can justify repair while formal verification remains inconclusive. Preserve both evidence states.

| Evidence or unresolved work | Existing stage and action | Required result |
| --- | --- | --- |
| Unknown operation, field, relationship, pagination, or required source coverage | `crm_inventory` / `investigate_source` | Resolve the exact claim through `crm-api-inventory`, using the same setup and retained evidence. |
| Established fetch, assembly, or serialization defect | `activation` / `repair_connector` | Follow [activation](activation.md), including direct resync for active targets or missing discovery receipts. Retain the required data through ordinary case-dump paths. |
| Executed connector output differs from committed attached readback | `activation` / `repair_persistence` | Repair the existing storage or attachment path and validate fresh readback. |
| Independently established reader, extraction, or comparison-rule defect | `case_data_verification` / `repair_verifier` | Correct the tooling against independent source evidence, preserving original bytes and provenance. |
| Fresh verification after repair, source changes, or transient execution failure | `case_data_verification` / `rerun_verification` | Use a successor plan after input changes. Resume the saved selection for unchanged-input retries. |
| Required populated examples, case types, or sampling history are missing | `case_data_verification` / `resolve_sampling` | Follow [sample reservation](case-data-verification.md#reserve-before-case-exploration). Use inventory for unknown metadata semantics. |
| Selected authentication or local prerequisites are missing | `setup`, `discovery`, or `activation` / `restore_prerequisite` | Restore the same authorized connection or selected dev targets through existing stages. |
| Cause is unknown | `case_data_verification` / `diagnose` | Establish the responsible stage with bounded evidence review. Keep confirmed findings open. |

Accepted representation diagnostics and explicit exclusions create no repair action.
An empty source collection establishes zero observed records. Request populated coverage only when that coverage remains required.
Do not infer a connector defect from an identity or reference error without checking reader, mapping, and capture evidence.
Unsupported source formats require an attested extraction path. Derived JSON cannot replace the original HTML or other source bytes.

## Dispatch and resume

1. Bind every action to source evidence, a target stage, a concrete task, and evidence that will close it.
2. Group findings with the same established cause. Record dependencies before executing actions.
3. Restore access, sampling history, and a protected reservation before case exploration.
4. Close source-semantic gaps in inventory before implementing a fetch plan that depends on them.
5. Invoke the selected stage with the continuation, setup, retained inventory, protected IDs, and remaining budgets.
6. Retain its receipt or failure, changed artifact hashes, measured usage, and cases inspected. Resume this loop after it returns.
7. Validate repairs on known regression cases. Then follow the independent verification procedure below.

The `rerun_verification` action owns successor-plan initialization, fresh execution, and verification after its repair and sampling dependencies complete.
Nested repair stages return their ordinary validation receipts without starting independent verification.
Apply this dispatch boundary when a stage reference directs verification after implementation.
Without an outer continuation caller, the top-level repair retains responsibility for fresh independent verification after regression validation.

Dispatch each ready action within the current request. A missing prerequisite blocks dependent actions, not unrelated offline work.
Require unique action IDs and existing, acyclic dependencies.
Use `evidence-name` for whole artifacts and `evidence-name#/json/pointer` for specific claims in the bound `evidence` artifacts.
Use the same provider, organization, tenant, credential selection, and authorized raw-case scope throughout.
A setup failure can leave provider, organization, and handoff null while a `setup` / `restore_prerequisite` action remains unresolved.
Retain unknown selections as null. Resolve them before dependent live work. Never invent targets to save the failure.
Retain the setup error and selected non-secret targets. Bind the real handoff before dependent live actions or a verified result.
Without it, block inventory, discovery, native activation restoration, and verifier reruns.
Explicitly limit any independent code-only repair task to offline inputs. It cannot claim native stage validation.
Reuse activation and resync validation. Do not introduce another fetch, upload, or attachment transaction.
Keep documents, structured CRM projection, nightly jobs, backfills, production writes, and publication outside this loop.

Use stable action IDs for the same problem across rounds.
Compute `input_sha256` from the sorted JSON map of immutable evidence artifacts supplied to that action.
Exclude mutable continuation state, counters, status, and receipts from this map.
Freeze an immutable task-input artifact when an action needs selected continuation fields.
Serialize that map as UTF-8 JSON with sorted keys, compact separators, and no trailing newline before hashing.
Derive the dispatch key from the action ID, stage, action, and `input_sha256`.
Before dispatch, check retained continuations and receipts for that key. Reuse completed stage work when its evidence remains valid.
Count `attempts` per dispatch key, including its one permitted transient retry.
Increment before dispatch. Preserve the counter when resuming the same key.
Start a new counter when changed evidence creates a new key. Retain earlier counters and receipts in predecessor continuations.
If dispatch has an unknown outcome, reconcile the ordinary job and run references before retrying a write.
A stage receipt completes that action's execution. New verification evidence must close the original finding.
Neither a patch, test result, report wording change, nor a stage's claim of success closes it alone.

## Preserve independent sampling

Add cases examined during diagnosis, inventory follow-up, implementation, and regression checks to the complete inspection history.
Pass current complete inspection ledgers through repeated `--inspection-ledger` arguments to `case-data reserve`.
Include newly inspected repair and regression cases.
Copy every excluded case ID from all inspection ledgers into the development-case list supplied to `case-data init`.
Keep this list complete even when an ID is absent from inventory or previous plans.
Reservation does not accept `--development-cases`. Supplying that list only at initialization can leave the reservation contaminated.
Pass the reserved IDs to every inventory session and direct reader. Keep the reservation outside repair and regression reads.
When frozen code, configuration, inventory, reader, population, or rules change, create a successor plan and independent sample.
Supply every earlier plan through repeated `--previous` arguments. Preserve all earlier inspection and development exclusions.
Use `case-data reserve`, `case-data init`, and `case-data verify` from the existing factory README.
Keep the default inventory pool while inventory work remains.
After inventory is complete, a successor reservation can use `--inventory-minimum 0 --inventory-complete`.
Supply the complete inspection history before using zero. Never use zero to permit untracked inventory reads.
Freeze revised inputs before reading the successor sample. Bracket ordinary dev jobs with independent source reads and committed dump readback.
Label known-case checks as regression evidence and saved-evidence comparisons as retrospective replays.
Neither replaces fresh independent verification of changed inputs.
For a transient retry with unchanged frozen inputs, resume the saved selection. Do not redraw after failure.
Incomplete inspection history cannot establish untouched cases. Recover and attest it, or establish a demonstrably untouched authorized population.
Exhausted populations require new eligible cases or another explicitly authorized population. A new seed does not restore independence.

## Bound the loop and retain results

Allow at most three repair rounds and one transient execution retry per unchanged action.
Start `round` at zero and increment before each repair cycle. Keep the count cumulative across resumptions.
Charge all stages, retries, and authentication recovery against the same remaining request and duration budgets.
Unknown historical usage does not create a fresh allowance. Recover the remaining budget before new live work.
An additional allowance does not make unknown historical usage usable by native verification tooling.
Before successor initialization, recover the numeric cumulative usage and bind updated limits through the supported plan inputs.
If the existing helper cannot enforce an authorized top-up, retain that blocker. Do not reset usage or invent a replacement budget.
Apart from the single transient retry, do not repeat an unchanged failed action without new evidence or a relevant repair.
Stop automatic continuation when a repair round adds no relevant change or new evidence.
Use successor artifacts to preserve history. Set `previous` to the prior continuation and retain original verification times and verdicts.
Record failures before report generation as evidence. A missing report cannot establish success.

| Continuation status | Meaning |
| --- | --- |
| `ready` | Authorized actions remain executable within the available limits. Continue dispatch. |
| `verified` | Fresh independent verification closes all required findings and checks for the frozen scope. |
| `needs_input` | Access, an explicit selection or allowance, or an authorized untouched population requires user input. |
| `incomplete` | Limits, missing evidence, unsupported tooling, or lack of progress prevents completion. Retain the exact next action. |

Use `needs_input` only when no independent authorized work remains executable and the agent requires user input.
Select continuation status from executable work, independently of the verification verdict.
Use `ready` while any authorized action can continue, including offline diagnosis when live work remains blocked.
Mark dependent actions `blocked` until their dependencies complete. `routing_check` records this availability without executing actions.
Never mark `routing_check`, retrospective replay, missing reports, or regression-only checks as `verified`.
Bind `verification` to the fresh independent report before setting `verified`. Schema validation checks artifact shape, not evidence truth.
Do not relax required scope or convert diagnostics into a formal pass to end the loop.
Attach the latest verification and unresolved continuation to the [standard summary](verification-summary.md).
