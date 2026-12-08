# Generate integration code with three workers

Use three parallel codegen workers by default when independent implementation tasks are ready.
Dispatch fewer workers when scope or dependencies provide less work. Do not create unrelated tasks to fill the pool.
Use this procedure inside [the workflow coordinator](full-workflow.md), including authorized repairs from [raw-case continuation](case-data-continuation.md).
This procedure changes implementation scheduling. Existing stages still establish execution, persistence, and verification evidence.
In `routing_check`, inspect task metadata and propose work only.
Do not create worktrees, launch workers, commit code, integrate results, or change historical task states in that mode.
The launch and integration procedures below apply only in `execute` mode.

## Establish the shared foundation

Complete setup and protected sample reservation before case exploration. Keep the complete inspection history and prior-plan exclusions.
For source-dependent implementation, create the brief after inventory establishes that component's required source claims.
For `self_serve_setup`, use the reviewed product enrollment contract and synthetic fixtures.
For `setup` prerequisite repairs, use the selected setup contract and offline fixtures. Keep the continuation action's `setup` stage.
Use `self_serve_setup` for customer self-serve implementation. Workers do not perform credential enrollment or login checks.
Setup codegen does not require CRM inventory unless its task depends on unresolved CRM source behavior.
Bind verified operations, pagination, tenant semantics, expected behavior, and explicit scope limits to retained inventory evidence.
Return unresolved source claims to inventory. A codegen worker cannot guess an endpoint or field meaning.

The coordinator establishes the shared auth/client interfaces, provider configuration, data models, and source-to-module boundaries first.
Bind that reviewed foundation in the task's hashed `contract` artifact. Record its actual source revision and relevant input hashes.
The coordinator owns shared clients, contracts, registries, lifecycle wiring, DTO changes, and generated files.
Workers request changes to those files through their result or blocker. They do not edit them concurrently.

For a full build, record separate implementation tasks for discovery, case dumps with normalization, and document sync.
Record setup UI separately when its contract permits independent implementation.
For scoped work, record each selected component. Record explicit scope exclusions for omitted components.
Register setup UI tasks before launching their workers, using reviewed product contracts and synthetic fixtures.
Those setup workers can start before CRM inventory.
Record selected CRM-backed tasks at the first inventory handoff, before dispatching the first CRM-backed worker.
That handoff must account for all selected discovery, case-dump, and document tasks, even when setup workers already ran.
Use `blocked` when a task lacks evidence or a shared interface. Name the missing input and the stage that can supply it.
Split out any part that has enough evidence to implement independently. Keep its unverified behavior outside the worker contract.
Reassess the tasks after each inventory update and on resume. Dispatch ready peers up to the worker limit.
Use task dependencies for required integrated interfaces only. Live validation has its own stage dependencies.
Keep CRM reads, application writes, and verification subject to their stage prerequisites.
A pause on live execution still permits authorized implementation with retained evidence and development fixtures.

## Record and dispatch tasks

Store codegen tasks in the optional `codegen` section of the [workflow checkpoint](workflow.schema.json).
Use [the codegen schema](codegen.schema.json) for its shape. Older checkpoints without this section remain readable.
Set `worker_limit` to three. `active_tasks` contains at most three unique task IDs, including launches with uncertain outcomes.
Require every active ID to reference an existing task. Include every worker that can still execute, including workers with blocked or stale tasks.
Check list membership, worker outcomes, and capacity together. Schema validation cannot establish those relationships.
The coordinator alone writes workflow state, task transitions, dispatch records, budget reservations, usage, and inspection history.
Workers write only owned implementation files in their worktree and immutable private result artifacts.

Each stable task ID records:

- Its owning implementation `stage`, task dependencies, reviewed `contract`, `inputs`, and `input_sha256`.
- The actual `base_revision`, unique `worktree` and `branch`, and exact repository-relative `owned_paths`.
- Its `execution_ref`, `attempts`, `seconds_reserved`, status, result, integration intent, and resulting or integrated revisions.
- A concrete `reason` for a blocked, failed, stale, or excluded task.

Validate unique, existing, acyclic task dependencies before dispatch. Require successful integration of each prerequisite result.
Resolve owned paths against the repository. Reject overlapping ownership, shared generated files, path traversal, and symlink escapes.
Create each worker's isolated git worktree and branch from the recorded foundation and required integrated dependencies.
Create the checkout with `git worktree add` at the recorded path and base revision. Launch the worker in that checkout.
Use agent-managed isolation only when the tool can honor the exact recorded path and base.
Verify the returned checkout, branch, and HEAD before editing. Never create an unrecorded second worktree.

Reserve a bounded duration for each dispatch from the shared remaining allowance before allocating another worker.
Do not grant every worker the full remaining budget. Reconcile actual usage once and release unused reservations after a terminal result.
`seconds_reserved` preserves the original dispatch allocation. The shared usage ledger records outstanding reservations, releases, and charges by dispatch key.
Reconcile unknown attribution before reallocating that allowance. Resuming a worker does not charge its recorded usage again.
Include the task ID, `base_revision`, `owned_paths`, `depends_on`, and `seconds_reserved` in the immutable contract before hashing dispatch inputs.
Include that contract in `inputs`. Assignment changes require a revised contract and dispatch binding, without restoring consumed allowance.
Bind source inputs to immutable base-tree blobs or retained snapshots. Owned implementation changes are outputs, rather than input drift.
Codegen workers have no live CRM request allowance. They do not share browser sessions, database writes, or storage jobs.
Give workers approved development fixtures and evidence references. Keep protected verification cases outside every worker's reads.
Workers do not spawn nested codegen workers or select independent verification samples.
An explicit `repair_verifier` contract can assign an independently established reader or comparison-rule defect and its owned files.
Preserve source evidence and original results. Require coordinator review and fresh independent verification after integration.
Workers cannot weaken required scope or coverage, remove assertions, or change criteria merely to close a finding.

Compute the dispatch input hash using the existing continuation contract's canonical hashing procedure.
Identify a dispatch by run ID, task ID, and its pre-dispatch input hash. Preserve that identity and attempts across resumptions.
Before launching, save `running`, increment `attempts`, and place the task in `active_tasks` in the same checkpoint.
Then launch independent ready workers together and save their execution references as they become available.
A missing saved execution reference does not justify repeating a launch.

## Collect and integrate results

A worker commits its owned implementation changes on its isolated branch, without pushing or publishing them.
It returns one immutable result artifact outside Git. Bind it to the task, dispatch inputs, contract, and actual worktree.
Include the actual `result_revision`, exact patch digest, changed-file list, focused checks and outcomes, usage, inspected cases, and blockers.
Uncommitted work remains recoverable in its worktree. It cannot receive `produced` status.
Retain original failure evidence. A worker's assertion that the code works does not establish a stage receipt.
The coordinator reads the actual result and worktree, then records `produced` or the applicable failure state.
Release the active slot only after the coordinator reconciles the worker's terminal outcome.
Dispatch another ready task without waiting for all peers.
Before ending the turn, account for every selected component in the checkpoint and dispatch any work that is ready.

Check every changed file against ownership. Recheck contract and relevant input hashes before accepting the patch.
Reject out-of-scope changes and stale evidence. Route a required shared-interface change back to the coordinator's foundation work.
Integrate accepted results one at a time in the coordinator's integration checkout.
Before changing that checkout, bind a private intent artifact in `integration` and save `integrating`.
The intent records the reviewed result, actual target revision and checkout, patch digest, and integration action.
After integration, record the observed `integrated_revision` and mark the task `integrated`.
Resolve conflicts against the reviewed contract. Retain changed patch evidence and rerun affected checks after a substantive resolution.

The coordinator combines registry and lifecycle changes after component integration.
If public DTOs or enums changed, run backend codegen and then frontend codegen once for the combined changes.
Run required repository checks against the integrated tree. Keep worker checks as component evidence.
`produced` means a code result exists. `integrated` means the coordinator accepted it. Neither status completes the parent stage.

## Resume interrupted work

Read `codegen`, task history, worker execution references, worktrees, and result artifacts before dispatching more work.
For an offline routing check, retain historical dispatches and referenced continuations in their original modes.
Do not convert them into new offline attempts.
Reconcile every `running` task with its actual worker and retained checkout. An uncertain launch continues to occupy its slot.
Preserve partial files, existing branches, attempts, and reservations. Do not overwrite a worktree or silently launch a replacement worker.
If retained evidence cannot establish the outcome, retain a blocked reconciliation action.
Keep the slot reserved until the original worker cannot still execute.
For `produced`, verify the retained result and integrate it when its inputs remain valid. Do not regenerate the same result.
For `integrating`, inspect the actual integration checkout and history before repeating a merge or cherry-pick.
Reuse an already integrated result only when ancestry or retained patch evidence and current files establish the same accepted change.

Recompute relevant input and contract hashes. Mark changed tasks and affected dependents `stale`, preserving their previous dispatch and result records.
Do not stale a worker solely because unrelated integration commits advanced HEAD while its bound inputs and foundation remained valid.
Stop affected workers and reconcile their outcomes before replacing a changed foundation or dispatching replacement tasks.
Release their slots only after confirming termination. Prepare the revised contract and worktree base before the next dispatch.
Carry consumed time, attempts, inspections, and limits forward. An unchanged transient failure uses the existing bounded retry rule.
Changed inputs do not restore the workflow budget or the raw continuation's repair allowance.

## Rejoin validation and the repair loop

Before final verification, integrate every task that affects its frozen inputs or record an explicit authorized scope exclusion.
Require no active or uncertain worker that can still change those inputs. Finish shared integration work and required checks first.
Freeze the actual combined source, configuration, inventory, reader, and comparison inputs through the existing verification procedure.
Run ordinary stage validation and independent verification against that integrated implementation, rather than a worker's branch.
Merge all worker-reported inspections into the complete history before a new independent selection.
Reused development and regression cases remain excluded. Existing successor-plan and untouched-sample requirements still apply after repairs.

An existing repair action can use this same three-worker pool for independent code changes within its authorized scope.
Retain the parent action's ID, continuation, round, attempts, closure evidence, and remaining budgets. Do not create another repair loop.
Integrate the repair, check known regression cases, and return to the existing verifier with the revised frozen inputs.
Neither a completed worker nor an integrated repair closes the original finding. Fresh independent evidence closes it.
Keep all required stage receipts and verification results current before the full workflow can complete.
