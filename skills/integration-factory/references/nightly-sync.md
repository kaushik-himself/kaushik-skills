# Add a provider to the nightly matter sync

Use this stage when the user asks for scheduled discovery, nightly case dumps, or nightly document refresh for a provider.
The provider must already have verified discovery, on-demand case dumps, and, if requested, document sync.
Read the integration, worker, data-ingest, and `document_extractor` `AGENTS.md` files before you change code.
Paths below are relative to `src/document_extractor/`. Resolve every symbol on the current revision before you edit.

Generate ordinary Butler code in the shared schedule. Do not add a provider-specific cron, workflow, or Celery fan-out.
Filevine Web is the in-repository example of a per-matter browser provider. Read its code and tests as you go.

## Trace the shared path

Read each stage and note where the provider is excluded or special-cased today:

| Stage | Code |
| --- | --- |
| Cron and fan-out | `workers/workflows/matter_sync/workflows.py`: `NIGHTLY_CRON`, `start_firm_runs`, `cms_discover`, `start_firm_case_dump`, `close_out` |
| Firm selection | `workers/workflows/matter_sync/firm_selection.py`: `scheduled_firms` |
| Discovery | `workers/tasks/integration_tasks/matter_discovery.py`: `plan_cms_matters`, `_discover_cms_matters`, `_discover_filevine_web_matters`, `_queue_filevine_web_nightly_dumps` |
| Selection example | `workers/tasks/integration_tasks/utils/filevine_web_nightly.py` and its test |
| Planning | `workers/workflows/matter_sync/steps.py`: `_plan`, `plan_dms`, `_stored_matters`, `close_out` |
| Firm dump planner | `workers/workflows/matter_sync/dump_plan.py`: the `BROWSER_DUMP_PROVIDERS` skip in the dump start |
| Dump classes | `common/tasks/case_dump_workflows.py`, `data_ingest/registry.py` |
| Job service | `services/llm_service/cp_integration/utils.py`: `get_unsupported_raw_only_job_keys`, `begin_integration_job_no_commit` (the `RAW_CASE_DATA_SYNC` dispatch), `service.py` |
| Queue semantics | `db/llm/cp_integration_job.py`: `queue_integration_job_request`, `set_integration_job_priority_args` |
| Dump task | `workers/tasks/data_ingest_tasks/matter_raw_data_sync.py` |
| Scheduler | `schedulers/integration_scheduler_main.py`: per-org concurrency and dump timeouts |

`workers/tasks/singleton_tasks/integration_poll.py` is the legacy Celery poll. Hatchet owns the schedule. Do not change the poll.

## Select the pattern

- **Per-matter browser or quota-bound provider.** Follow Filevine Web. Discovery owns the dumps: it queues one `RAW_CASE_DATA_SYNC` job per selected matter. Keep the provider out of the firm dump planner.
- **Batch API provider with a verified firm-wide dump.** Register its runner in `data_ingest/registry.py` and let `DumpPlanner` plan the dump. This reference does not cover that path.
- **Alternate transport for an existing CRM.** Follow Neos Web (`integrations/neos_web/`). Keep the existing CRM enum and schedule.

The rest of this reference covers the first pattern.

## Add the rollout gate

Add a per-org boolean LaunchDarkly flag `<provider>-scheduled-discovery` to `clients/feature_flag_client/feature_flag.py`.
Put it beside `FILEVINE_WEB_SCHEDULED_DISCOVERY` with a comment that names its scope and states "Bucketing key: organization_id."
A new flag starts off. Add a `feature_flag_local.py` entry that returns `False`, beside the Filevine entry. `test_feature_flag_local.py` fails for any flag that `FeatureFlagLocal` does not handle.
Tell the user that someone must create the flag in LaunchDarkly. Do not create it yourself.

Check the flag in every place that excludes the provider today, and in the discovery gate:

1. In `_discover_cms_matters`, copy the Filevine gate: skip with `actually_ran=False` and a `<provider>_scheduled_discovery_skipped` log unless `force`, `is_user_triggered`, or the flag is on.
2. If `scheduled_firms` skips the provider, select its firm only when the flag is on for that org. Keep the set-wide exclusion and add a check for this provider inside it: `if firm.crm_provider in RAW_CASE_DATA_ONLY_PROVIDERS and not (firm.crm_provider == <provider> and <flag on>): continue`.
3. If the job service refuses the provider's discovery jobs, allow `NEW_MATTER_DISCOVERY` and `FULL_MATTER_DISCOVERY` only when the flag is on. The Hatchet run opens a discovery row through this check.

A provider in `RAW_CASE_DATA_ONLY_PROVIDERS` (`integrations/common/case_data.py`) needs items 2 and 3.
List every use of that set first. Change only the discovery-related checks.
Keep the `MATTER_SYNC` rejection, activation, alert mapping, `bulk_attach_s3_uri` stub rule, and legacy poll unchanged.

## Add the discovery branch

Add `_discover_<provider>_matters(inputs, credential_check) -> CmsDiscoveryOutcome` and route to it after the gate.
Return `MatterDiscoveryResult(actually_ran=False)` for `credential_check_only`, because the branch stores matters.
Copy the Filevine structure:

- Build the client with `get_crm_sync`. A failure returns `build_discovery_failure(<provider>, SyncOperation.DISCOVERY_CRM_BUILD_CLIENT, e)`.
- List with the connector's verified listing. A failure returns `SyncOperation.CRM_LIST_MATTERS`. Close the client in `finally`.
- Stamp the credential check after a successful listing. After a failure, stamp it only when the failure scope is `IntegrationFailureScope.ORGANIZATION`.
- Rebuild each listed identifier with `createAsInactive: True`, as `_store_filevine_web_matters` does: `CPExternalMatterIdentifier.model_validate({**matter.model_dump(mode="json", exclude_unset=True, by_alias=True), "createAsInactive": True})`. Do not rely on the connector to set it.
- Store the identifiers with `self._batch_sync_external_matters`, the worker's ordinary upsert, as Filevine does. It creates new matters inactive and renames existing ones. Do not use `initial_import_only` here: the worker route does not expose it, and that policy belongs to the discovery stage's local entry point.
- A store failure returns `build_discovery_failure(EVE_API_PROVIDER, SyncOperation.DISCOVERY_SYNC_EXTERNAL_MATTERS, e)`.
- Log `matter_discovery_matters_stored` with `crm_provider`, `listed_count`, `created_count`, and `failed_count`.
- Sync team roles only if the connector overrides `list_team_roles`. Skip them when it only inherits the empty default from `AbstractCrmSync`.

A connector listing must fail on an incomplete listing. Never close or delete a matter because the listing left it out.
Put matter IDs in `new_matter_ids` or `existing_matter_ids` only if the provider has a structured matter sync.
A case-data-only provider returns `MatterDiscoveryResult(actually_ran=True, crm_provider=<provider>)` with no IDs.
Otherwise `_plan` writes them into CMS pages, and the service refuses each `MATTER_SYNC`.
Set `change_window_covered_through` and `store_changes` only from a verified change feed. With no feed, move no cursor.

Run the nightly selection only when `not (inputs.force or inputs.new_only or inputs.is_user_triggered)` and `not inputs.settings.sync_disabled`.
That matches Filevine: weekday full runs also run it. Make it nightly-only only if the user asks.
User-triggered and forced runs list and store. They queue no dumps unless a change feed already selects them.

## Select the matters to dump

Write a pure function in `workers/tasks/integration_tasks/utils/<provider>_nightly.py`. It does no I/O. The caller injects `read_dump_time`.
Model it on `filevine_web_nightly.py`:

- Constants: `FULL_REFRESH_INTERVAL = timedelta(days=7)` and `REFRESH_SHARE_PER_RUN = 1 / 7`, each with a one-line comment. Change them only from measured capacity.
- A `StrEnum` of pick reasons, and a frozen dataclass with `matter_ids`, `picked_counts`, `active_count`, `skipped_count`, `unchanged_count`, and a deferred count.
- Active matters only: skip `inactive is not False`, `closed`, `case_dump_only is True`, missing `crm_args`, and other providers.
- Skip a matter with an open dump job. If the dump starts documents, also skip a matter with an open document job.
- `NO_DUMP` matters come first and are not capped.
- Use a `CHANGED` rule only when the summary carries a reliable activity time. Compare it with a run margin, as Filevine does. Keep these picks outside the overdue share.
- For `REFRESH_DUE`, select dumps older than `FULL_REFRESH_INTERVAL`. Sort by stored dump time, oldest first, then by matter ID. Select up to `ceil(active_count * REFRESH_SHARE_PER_RUN)`.
- Use only dump age or verified case activity to qualify a repeat dump. This keeps the overdue share available when document sync repeatedly fails. After a successful dump, the document handoff starts another document sync.

Add the queue method `_queue_<provider>_nightly_dumps` beside the Filevine one:

- Return early unless `DATA_INGEST_BUCKET` has a value and the `RAWCASEDATAINGEST` toggle is on.
- Read the external matter summaries and the org's open jobs with `_org_integration_jobs`.
- Read dump times with a `stored_dump_time(s3, bucket, organization_id, matter_id)` helper. Put it in the module that defines the provider's `PROVIDER_KEY` and on-demand dumper, for example `data_ingest/<provider>/dumper.py`. Use `head_object_or_none` on `record_key(organization_id, PROVIDER_KEY, matter_id)`. Import it into `matter_discovery.py` under a provider-specific alias, because Filevine's `stored_dump_time` is already imported there.
- Queue with `_batch_create_integration_job_results(RAW_CASE_DATA_SYNC, ids, SYSTEM_LOW, QueueType.BACKGROUND, task_priority)`.
- Wrap the reads and the queue in one `try`. Log `<provider>_nightly_dumps_failed` with `logger.exception`. A failure must not change the run's result or cursor.
- Log one `<provider>_nightly_dumps_queued` line with every count.

## Keep one dispatcher for each dump and store

- Add the provider to `BROWSER_DUMP_PROVIDERS`, so the firm dump planner never plans a dump for it. Without it, a selected firm's nightly `case_dump` reaches the planner, which raises `CaseDumpUnsupportedError` every night. Update the set's comment if it names one provider's behavior.
- Do not add the provider to `PER_MATTER_DUMP_PROVIDERS`, `HATCHET_MATTER_DUMP_PROVIDERS`, or `MATTER_DUMP_TASKS` unless its dumps move to Hatchet.
- Confirm that `PROVIDER_ON_DEMAND_DUMPERS` has its dumper and that the scheduler dispatch picks its dump task.
- If the provider's case dump starts its document sync, keep the store out of Hatchet links. Add it to `CASE_DUMP_DOCUMENT_STORES` in `common/tasks/case_dump_workflows.py` (create the set if absent) and skip that set in `MatterSyncSteps._stored_matters`. Otherwise the link fails the service's document-job checks every night.
- `plan_dms` and `matter_folder_tree_to_map` still build the provider's DMS client every night, which can call its provider (CloudLex validates its Anchor task). They tolerate `NotImplementedError` and log other errors. Do not change them.

## Start documents from a scheduled dump

Follow Filevine: every successful dump starts the matter's document sync, whoever queued the dump.
`FilevineWebMatterRawDataSyncTask._queue_documents_sync` never reads the request level or `from_matter_discovery`.
Do not try to detect a "scheduled" dump. `queue_integration_job_request` keeps `from_matter_discovery` only on a `USER_REQUESTED` request, and bulk activation also queues dumps at `SYSTEM_LOW`.

The document job takes the dump's priority instead:

- A user's dump (`request_level != SYSTEM_LOW` and not `from_matter_discovery`) starts a `USER_REQUESTED` document job. Activation and Resync are user dumps.
- Every other dump (the nightly, bulk activation) starts a `SYSTEM_LOW` document job with `queue_type=QueueType.BACKGROUND`.

If the service guards the handoff:

- At dispatch, record the document job's request level in the dump's run details with a named constant beside the existing handoff key. Pop it in each place that pops the handoff key: the handoff and `finish_integration_job`.
- At the handoff, read that level. Default to `USER_REQUESTED` for a run started before the key existed.
- Relax a user-only request-level guard only for the case-dump handoff. Keep the matter-link, run-ownership, task-pin, and document-disabled checks.
- Set `is_user_triggered` for the document job only when its request level is `USER_REQUESTED`.

This changes bulk activation: n activated matters start n document syncs on the provider's logins. State that behavior change and its capacity risk in the MR description.

Do not change the dump task's hard-coded `QueueType.DEFAULT`, the scheduler's per-org concurrency, or the busy-retry limits. Filevine dumps share them.

## Test the change

Add one focused test for each regression. Do not add permutations:

- The selection function: order, the share, and the skips in one test. Count the active matters by hand before you assert them.
- Discovery with the flag on: the branch stores the listing with `create_as_inactive=True`, even when the connector leaves it unset. It queues the expected dumps at `SYSTEM_LOW` on `BACKGROUND`. Copy the Filevine nightly test in `test_matter_discovery.py`.
  For a case-dump-owned document store, test one overdue dump and one fresh dump. Give the fresh dump a failed document job and no new case activity. Verify that the run queues only the overdue dump.
- Discovery with the flag off: no listing, no store, no queued dump.
- Firm selection, parametrized on the flag, if you changed it.
- The service eligibility check: discovery allowed and `MATTER_SYNC` still refused, if you changed it.
- The link planner skip, beside the Filevine staged-store test in `workers/workflows/matter_sync/test/test_steps.py`.
- A database-backed service test of the background handoff. Parametrize it over the nightly (`from_matter_discovery=True`) and bulk activation (`False`). queue the dump `PENDING` at `SYSTEM_LOW`, start it `RUNNING`, call the handoff, and check that the document dispatch is `BACKGROUND` with `is_user_triggered=False`. Extend the provider's lifecycle test, whose existing activation and Resync cases cover the user-level handoff.

In a fresh worktree, load the environment with `bash -c 'eval "$(direnv stdlib)"; source .envrc >/dev/null 2>&1; ...'` from the repository root.
Run `./lint.sh fix`, the changed test files with their markers, the provider's existing tests filtered by name, and `just verify`. Leave the wide suites to CI.

## Report

State the flag name, and that someone must create it in LaunchDarkly.
List each deviation from Filevine and its reason, for example no change feed or case-dump-owned documents.
Name the capacity risk: identities, slots per identity, lane wait, and `MAX_BUSY_ATTEMPTS`, and the log line to watch on the first night.
State that you did not run a scheduled night end to end, unless you ran one.
