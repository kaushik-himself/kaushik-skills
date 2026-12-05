# Run or resume the complete integration factory

Use this coordinator by default for integration runs, including new builds, continuation, and repairs.
Follow [the runner intake](../SKILL.md#choose-the-workflow) before dispatch. An explicit choice in the current request satisfies that intake.
Credential or connection setup only bypasses the broader workflow chooser and selects setup with its applicable final checks.
Do not infer a broader run or require data-stage work for that scoped entry.
The factory agent executes existing stages. The checkpoint records progress. It does not execute connectors or replace ordinary application jobs.
Read each stage's existing instructions when dispatching it. Use the Butler README for its commands and artifact contracts.
Check each stage's required Butler helpers when dispatching that stage. Do not preflight later stages before startup or auth.
Resolve missing source dependencies through development work only when the request permits code changes.
Otherwise, retain a blocked step and continue independent authorized work. Missing helpers cannot establish completion.

## Start the selected workflow

For a broader run, record the runner's choice as `entry_mode`: `fresh`, `continue`, or `fix`.
A setup-only entry can omit `entry_mode` when no broader choice applies.
This choice selects the workflow. The checkpoint's separate `mode` still controls execution or an offline routing check.
In `routing_check`, inspect supplied metadata and report proposed stages without dispatching authentication, CRM reads, or application jobs.
Apply execution instructions below only in `execute` mode.
Preserve the selected provider, organization, tenant, connection, and requested scope when resolving existing work.
For a fresh run, follow [deterministic startup](startup.md) to collect nonsecret metadata and initialize its private workflow checkpoint.
Bind startup metadata to setup inputs. Dispatch setup through the ordinary stage procedure before trusted setup or enrollment.
Persist its running attempt and dispatch key before the trusted component starts. Resume only the selected stages after setup returns.
Apply startup's browser-access prerequisites before selected inventory work. Continue setup-only runs with scoped final checks.
For continuation or repair, use the supplied checkpoint or bounded local artifact metadata to identify the selected run.
Ask the runner directly when the target is missing or several local runs match.
Search Slack, Linear, project sources, or other chats only if the runner requests that search.
Do not open CRM case payloads to identify a run or request credentials already held by the trusted setup component.

| Runner choice | Start here | Work to execute |
| --- | --- | --- |
| **Start fresh** (`fresh`) | Collect CRM, organization, and auth choices through the [startup CLI](startup.md). Bind its artifact to the checkpoint and dispatch setup. | Run inventory when selected, then the existing development workflow within the requested scope. Preserve application data and earlier run artifacts. |
| **Continue existing** (`continue`) | Locate the selected workflow checkpoint and its latest continuation. | Reconcile active jobs, verify retained evidence, and resume unfinished or stale steps. When no checkpoint exists, seed one from the existing integration and validated artifacts. |
| **Fix existing** (`fix`) | Locate the selected integration, reported failure, and available findings or receipts. | Diagnose the issue and run its responsible stages, prerequisites, and verification. Keep unaffected stages outside the repair scope. |

For continuation without a checkpoint, retain known usage, inspection history, prior plans, and execution references when creating resumable state.
Missing evidence remains unfinished. Do not infer successful validation from checked-in connector code.
For a repair without a known cause, start bounded diagnosis or the relevant verifier within the reported scope.
Raw-case defects use the existing raw-case verifier and continuation loop. Document defects use the document stages and independent document verifier.
Setup, discovery, projection, and scheduled-refresh defects return to their existing responsible stages with their required validation.
If the runner has not identified the integration or issue, resolve that selection before starting a repair.
Use `routing_check` only for an explicit offline routing evaluation or planning-only request.
An audit uses `execute` for authorized evidence collection and verification, with repair stages excluded.
A repair choice does not expand an explicitly limited request into a complete rebuild.
Fresh state does not delete earlier evidence, make inspected cases untouched, authorize all-matter activation, or reset an inherited allowance.
After recording the choice and resolving required inputs, execute the selected workflow rather than stopping at a proposed plan.

## Select the scope and retain state

Reuse the setup, selected connection, tenant, inventory, private evidence directory, and authorized development targets.
A fresh complete development request includes every step below except production rollout, unless the user specifies a narrower scope.
Keep the resumable scope in `binding.scope`. Change it only when the request changes the run's lasting scope.
Record temporary limits in `invocation`, with `scope`, `temporary: true`, and the selected step IDs.
Keep deferred steps in their durable states. Do not mark them excluded solely for a temporary limit.
Dispatch only steps selected for this invocation, including their required prerequisites. Preserve earlier evidence and unfinished work.
On an ordinary resume without a new limit, select the durable scope and revalidate deferred steps before dispatch.
Recover earlier durable scope from history for checkpoints that stored temporary exclusions without an invocation record.
A finished temporary invocation leaves the workflow incomplete while durable required stages remain unfinished.
Repair selects only affected stages and their required prerequisites and verification.
Record an explicit scope reason for each excluded step. Missing evidence, tools, or access blocks a required step. It does not exclude it.
An existing implementation can satisfy a step through current validation evidence. Its presence in source code alone cannot satisfy it.
Production rollout requires authorization for its named deployment and workflows. A full development request does not select it.
Keep a requested rollout blocked while its approval is missing. Save its approval binding as null until approval exists.
Do not mark it pending, running, or completed without that authorization artifact.
Keep publication, tenant enablement, backfills, and production schedules within the existing stage's authorization boundaries.
For an audit-only request, execute its authorized verification procedure and retain unresolved findings without making repairs.
When fresh audit evidence requires ordinary development jobs, execute them only within the audit's requested scope.

Maintain a private `workflow.json` using [the workflow schema](workflow.schema.json).
For fresh runs, retain `startup.json` as a setup input. Its metadata receipt cannot complete the setup step.
Set `entry_mode` when the broader intake or current request supplies that choice. Setup-only checkpoints can omit it.
Bind the provider, organization, setup handoff, and authorized scope. Resolve unknown setup values before dependent execution.
Retain the cumulative request and duration budget with its existing usage ledger. Never reset usage when resuming or changing stages.
Keep case values, selected IDs, original responses, credentials, and sessions in restricted artifacts outside Git and aggregate handoffs.

The coordinator is the sole checkpoint writer, including codegen tasks, shared usage, and inspection history.
Codegen workers return immutable implementation results. The coordinator records their observations and the existing stages' validation receipts.
Before replacing a checkpoint, archive its exact bytes privately and bind them through `previous`.
Write the replacement through a temporary file and atomic rename. Retain private file permissions and all earlier checkpoints.
Persist before dispatch, after obtaining a job reference, and after collecting a result or failure.
Include the latest checkpoint path in progress handoffs and the completion report.

## Dispatch existing stages

Setup completion does not require a fresh-login, reauthentication, MFA-challenge, or protected tenant-read probe.
Complete its configured-reference checks and record **login: not tested**. Do not block setup solely because login is unverified.
Actual data stages keep their ordinary reads, authentication behavior, and tenant/scope validation. Do not add a dedicated login test.

Use these step IDs in the checkpoint. Dependencies represent required evidence, rather than a second connector execution framework.

| Step | Existing stage or procedure | Evidence required for completion |
| --- | --- | --- |
| `setup` | [Bind the inputs](../SKILL.md#bind-the-inputs) and trusted configuration | Configured credentials or selected identity, connection, grant, and handoff references with development scope. Record login as not tested. |
| `self_serve_setup` | [Customer setup](self-serve-setup.md) | The ordinary firm-admin flow and its required setup checks. It can run alongside inventory. |
| `sampling` | [Early reservation](case-data-verification.md#reserve-before-case-exploration) | Metadata population, complete inspection history, and protected untouched cases before detailed exploration. |
| `crm_inventory` | `crm-api-inventory` | Retained inventory, inspected-case ledger, source evidence, and resolution of claims required by later stages. |
| `discovery` | [Discovery](../SKILL.md#assess-discovery-evidence) | Complete eligible identity listing, observed inactive local matters, validation receipt, and rerun evidence. |
| `activation` | [Activation and resync](activation.md) | Explicit targets, fresh ordinary case-dump runs, committed readback, active local rows, and rerun validation. |
| `normalization` | [Normalization](normalization.md) | Runtime normalizer, independent source reconciliation, CRM projection checks, and the stage's replay or attachment evidence. |
| `case_data_verification` | [Raw verifier](case-data-verification.md) and [repair loop](case-data-continuation.md) | Fresh independent verification that closes required findings and coverage for the current frozen inputs. |
| `documents` | [Document sync and lifecycle](documents.md) | Ordinary document runs, original readback, rerun evidence, and requested activation/resync handoffs. |
| `document_verification` | [Document verifier](document-verification.md) | Independent complete-list reconciliation and sampled committed-original byte checks for the current frozen inputs. |
| `nightly_sync` | [Scheduled discovery and refresh](nightly-sync.md) | Shared-path implementation, rollout gate, required checks, and any explicitly requested scoped scheduled execution. |
| `final_checks` | Repository checks and [verification summary](verification-summary.md) | Required checks on the final source, current stage receipts, and a report that states tested scope and unresolved limits. |
| `production_rollout` | [Production Anchor rollout](production-rollout.md), when authorized | Reviewed source, exact published versions, verified pins, and the stage's separate deployment observations. |

The normal validation path is setup, sampling, inventory, discovery, activation, normalization, raw verification, documents, document verification, nightly sync, then final checks.
This path governs live validation and stage completion. [Parallel codegen](parallel-codegen.md) uses separate implementation dependencies within the same workflow.
Generate contract-ready components before their live validation prerequisites complete. Keep their parent stages unfinished until ordinary validation succeeds.
Production rollout follows final checks when selected.
Customer setup must complete before final checks only when selected. It can continue independently of inventory.
For scoped runs, build final-check dependencies from selected pre-rollout stages and their required prerequisites.
Never make `final_checks` depend on itself or `production_rollout`. Selected rollout depends on completed final checks.
Exclude unrelated customer setup without adding it as a required dependency.
Sampling may discover API catalog and population metadata before detailed inventory. It must protect cases before business payload inspection.
Complete normalization changes before freezing the final raw verification plan, so that validation covers the actual dump writer.
During a coordinated build, activation returns its ordinary receipts without selecting or reading the independent raw holdout.
The coordinator dispatches raw verification after all selected stages that change its frozen inputs have integrated.
Adapt dependencies only when the existing stage permits it. Record the evidence supporting the change.
Keep discovery and case-dump-only validation free of document side effects. Test lifecycle handoffs through the document stage's combined evidence procedure.
Record nightly implementation checks separately from an observed scheduled run. Do not claim end-to-end scheduled execution from unit checks.

1. Validate the checkpoint, current bindings, dependencies, and retained receipts before selecting work.
2. Select a required unfinished step whose dependencies have current successful evidence.
3. Bind its actual inputs and compute `input_sha256` as the continuation contract specifies.
4. Save `running` and increment its attempt count before dispatch. Pass existing artifacts, protected cases, and remaining budgets.
5. Execute the existing stage and retain its native plan, report, receipt, execution references, usage, and inspected cases.
6. Check its completion evidence. Use the existing report or validation receipt. Retain a hashed result record when that stage has no receipt type.
7. Save the result, invalidate affected work, and continue with another executable step in the same request.

For a build or repair, bind completion to the final source and inputs recorded by its native receipt.
Retain the original dispatch input map, dispatch key, attempts, and execution references in checkpoint history before rebinding the result.
Require unique, existing, acyclic dependencies. Excluded steps cannot satisfy required dependencies without the existing stage's supported alternative evidence.
Use the [three-worker pool](parallel-codegen.md) to dispatch ready implementation tasks without waiting for a whole batch.
At the first inventory handoff and after each inventory update, assess discovery, case-dump, and document implementation separately.
Record each task or its specific blocker. Evaluate the codegen queue before selecting live validation work and before reporting a stop.
The coordinator reserves allowances and integrates results. Workers do not write shared state or execute live integration jobs.

## Resume and repair

Read the latest checkpoint, its history, and referenced raw-case continuation before issuing another job.
Reconcile saved codegen handles, worktrees, results, and interrupted integration before replacing workers or freezing verification inputs.
Verify referenced artifact hashes and recompute each retained step's input hash from the actual files.
Include relevant source files, configuration, setup, inventory, plans, comparison rules, readers, and dependency receipts among those inputs.
Bind only artifacts that affect that step's result. Document evidence before removing a previously required binding.
Reuse a completed step only when those inputs, result artifacts, scope, and required freshness remain valid.
Mark changed results and affected dependent steps `stale`. Retain their earlier receipts in history, then schedule the required validation again.
A dependency cycle or an invalid checkpoint requires correction before dispatch. Do not guess the next step.

Identify each dispatch by run ID, step ID, and its pre-dispatch input hash.
Recover that key from dispatch history when completion inputs differ. Preserve attempts and execution references for that dispatch across resumptions.
Reconcile a saved `running` step with its ordinary job and execution records before dispatching again.
If a write's outcome remains unknown, block that dispatch and retain the exact reconciliation action. Do not retry the write blindly.
Unchanged failed execution permits one transient retry within the remaining budget. Further attempts need new evidence or a relevant repair.
Stop repeated work that adds no relevant change or evidence. Changed inputs do not restore consumed budget.

When raw verification fails, is inconclusive, or cannot produce a report, invoke [raw-case continuation](case-data-continuation.md).
Reference its latest artifact in the raw verification step's `continuation` field. Keep its original reports and verdicts unchanged.
Let that loop dispatch its existing setup, inventory, discovery, activation, or verifier actions and enforce its cumulative repair limit.
Its implementation actions can use the same codegen pool under the original action, scope, round, and remaining allowance.
Return integrated code to the existing responsible stage. Worker results cannot close the original finding or replace independent verification.
The coordinator does not create another repair counter or refresh the loop's allowance.
Reconcile workflow and continuation usage against the same ledger before and after dispatch. Charge each observed operation once.
Import returned stage receipts into their owning workflow steps only when those receipts establish the step's full completion evidence.
Invalidate uncovered dependent evidence. Bind raw verification to the successful final plan's actual frozen inputs and report.
Retain the original dispatch history. Pre-repair hashes alone must not invalidate that newly verified result or consume another sample.
Revalidate prerequisites that the loop's receipts do not establish. Do not import a targeted repair receipt as full-stage completion.
Keep the raw verification step unfinished while its continuation has unresolved required work.
Only current fresh independent evidence can complete it. A completed repair action or regression check cannot do so.

Merge inspections from every stage into the complete history, including raw verification, document work, nightly checks, and failed reads.
Retain immutable history snapshots for frozen plans. Later inspections alone do not invalidate an earlier independent comparison.
Use the updated cumulative history for new selections. Do not overwrite history artifacts bound to earlier plans.
Use that history, development cases, prior plans, and protected reservations through the existing sampling procedures.
Do not reuse raw verification cases as untouched document cases, or inspect protected raw cases while implementing documents or nightly behavior.
Changed frozen inputs require successor verification plans and fresh untouched samples under the existing verifier rules.
An unchanged transient retry resumes the saved selection. Neither another seed nor a workflow restart restores independence.
If later document or nightly work changes dump code, configuration, or other bound inputs, invalidate the affected raw and projection evidence.
Freeze the revised inputs and verify them again before completion. Apply the document verifier's corresponding rules to changed document inputs.
Return non-raw source gaps to inventory and defects to their existing responsible stage. Keep their findings open until that stage's required evidence closes them.

## Finish or retain the next action

Use `ready` while authorized work can execute. Use `running` while dispatched work remains active or requires outcome reconciliation.
Use `needs_input` only when user input is necessary and no independent authorized work remains executable.
Use `incomplete` for exhausted limits, unsupported tooling, unresolved evidence, or lack of progress. Retain an actionable next step.
Blocked live work does not stop independent authorized offline work.

A normalization-only retained-file replay can exclude setup and live stages when its native receipt needs no handoff.
Record that scope explicitly. It does not establish authenticated access or live integration readiness.
Before `complete`, recheck all required steps against the final relevant source and configuration.
Require no active codegen workers and no required unintegrated results. Freeze the integrated implementation before independent verification.
Require current successful receipts, closed required findings, and the requested coverage. Exclusions need explicit scope reasons.
A selected production step also needs its rollout evidence. Excluded production work is not a production-readiness claim.
Never complete from a routing check, enqueued job, code patch, historical replay, regression-only result, or raw-case pass alone.
Schema validation checks structure. The coordinator still checks dependency semantics, actual hashes, authorization, and evidence truth.
Use the standard verification summary with separate raw-data, projection, document, nightly, and rollout results where selected.
For self-serve setup, carry fixture coverage and untested live behaviors into the final summary.
Do not describe fixture-backed configuration coverage as successful live enrollment or reconnect.
Attach the workflow checkpoint, latest continuation, source revision, stage evidence, measured usage, and precise remaining limits.
Keep document completion limited to confirmed downloads and original-byte checks. Do not wait for preprocessing or indexing.
