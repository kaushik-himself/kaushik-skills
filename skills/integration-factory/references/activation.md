# Activate and resync matters with case dumps only

Use this stage for requested activation, resync, or repairs to an existing case-dump connector.
Read the factory README for helper commands and the typed execution contract.
Keep the discovery stage's eligibility, identity, transport, and tenant guarantees.

For repairs to active matters, use ordinary resync even when a discovery receipt exists. Do not reactivate them.
Preserve their first-activation timestamps and actors, including legacy `inactive=NULL` rows.
For active-target repairs or targets without discovery receipts, use the [standalone resync contract](case-data-verification.md#continue-the-same-integration).
Validate explicit local targets, source identities, tenant evidence, ordinary resync jobs, and committed readback with that existing contract.
Retain existing discovery receipts as provenance. Their presence does not require another activation.
Direct resync receipts do not establish discovery or complete activation of inactive matters.
Use the initialization, `activation validate-local` command, and activation completion criteria below for activation of inactive discovered targets.
For direct resync, use `RawDataValidationPlan` with `validate_local_activation` directly. Never fabricate discovery artifacts.

## Bind the stage

Reuse the setup handoff, selected connection, inventory, discovery plan, and successful discovery receipt.
Verify their provider, connector, organization, and digest bindings.
Require the activation execution's native tenant to match the successful discovery execution and initialized plan.
Select explicit external IDs from the discovered local matters within the user's authorized scope.
Do not activate every discovered matter merely because discovery enumerated the account.
An empty selection is incomplete. A sample manifest does not authorize its samples for activation.
Use the same nonsecret connection configuration, with activation-specific fields when necessary.
Record its digest and all generated source digests before execution.

Initialize and assess an activation plan with the factory helpers.
Select the case-data operations and attest their matter binding, coverage, pagination, and read behavior.
Bind claims to the actual request parameters, response fields, or recipe mechanisms that code will consume.
Include applicable related collections and their pagination, not just a root case response.
Distinguish an observed empty collection from a failed, inaccessible, or omitted resource.
List operations with verified successful empty-response semantics in `no_content_operation_ids`.
The evidence must show HTTP 200 or 204, zero response bytes, and a complete response body.
Retain their no-content status and complete-body evidence. Do not describe a missing body as observed JSON null.
Declare native HTML reads in `html_operation_ids`, within the case-data selection and disjoint from no-content operations.
Require HTTP 200, HTML or XHTML media, positive bytes, `body_complete: true`, and `truncated: false`.
Retain the original `NON_JSON` classification. Keep all ordinary read, replay, matter-binding, and pagination evidence.
Empty-response evidence does not establish the shape or pagination of populated data.
Disclose empty-only sections and request inventory follow-up before supporting their populated forms.
Record evidence for optional resources and any exclusions that define the requested dump.
Every selected source operation must be an evidence-classified read.

When evidence is missing, retain the scoped inventory request and invoke `crm-api-inventory`.
Pass the same setup, selected connection, inventory, and exact unresolved claims.
Do not investigate the gap inside activation, infer missing endpoints, or waive coverage.
If inventory changes, rebuild and revalidate affected discovery bindings before reassessing activation.
A ready brief supports implementation within existing authorization. It does not grant new access or establish production readiness.

## Generate ordinary connector code

Extend the discovered provider's normal Python code.
Keep provider behavior in code and firm-specific IDs, fields, status choices, and storage configuration in per-firm configuration.
Do not create a shared declarative connector executor.
Runtime code must not import the development-only `analysis.*` helpers.
Read applicable integration and data-ingest `AGENTS.md` files before changing those directories.

Paths below are relative to `src/document_extractor`.

| Concern | Repository reference |
| --- | --- |
| Per-record dump contract | `data_ingest/common/runner.py`: `OnDemandRecordDumper` |
| On-demand dump dispatch | `data_ingest/common/on_demand.py`: `dump_one_record` |
| Separate registration surfaces | `data_ingest/registry.py`: `PROVIDER_ON_DEMAND_DUMPERS`, `PROVIDER_INGEST_RUNNERS` |
| Attach a completed dump to existing rows | `services/llm_service/cp_tab/service.py`: `attach_s3_uris` |
| Application readback | `services/llm_service/cp_tab/service.py`: `CPTabService.get_raw_data` |
| Activation metadata and side effects | `services/llm_service/cp_tab/activation_utils.py`: `activate_cp_tab_no_commit` |
| Hidden loader stub meaning | `db/llm/cp_tab.py`: `CPTab.is_case_dump_only` |

Implement `OnDemandRecordDumper` and register it in `PROVIDER_ON_DEMAND_DUMPERS`.
Use `dump_one_record` through the shared raw-data worker for activation and resync.
Declare the same capability in the service's supported-provider set.
Wire the provider's normal configuration, authentication, factory, and job dispatch paths.
Keep nightly registration separate. An on-demand dumper does not require a nightly runner.
Registering a dumper alone does not establish normal activation or resync support.

`CPTab.s3_uri` identifies the attached raw case dump.
Use `attach_s3_uris(..., create_stub_if_missing=False)` when reusing its link-only path.
Check skipped and failed IDs. A missing discovered row must not produce a hidden loader stub.
`case_dump_only` identifies hidden loader matters. It is not an activation option and must not hide selected matters.
A `CPExternalMatter` object or its structured fields alone does not prove raw-dump storage and attachment.

Use the ordinary activation service for selected inactive targets. Use the raw-data resync entry point for active targets.
Keep provider fetch, storage, and parsing code in runtime-shipped integration and ingest modules.
The local validation command invokes and observes these paths. It must not implement another activation or attachment transaction.
Verify the localhost destination, organization, provider, selected row IDs, and storage destination before writes.
Permit only development storage within the selected organization's configured prefix.
Preserve existing provider links, visibility, access restrictions, and organization settings.
Reject missing, conflicting, hidden, closed, deleted, or ineligible targets before changing them.
Reject lead tabs even when they carry CRM identifiers.
Resolve the actor's project access through the shared scoped service before fetching or mutating the target.

Inspect shared activation and raw-data helpers before wiring the provider.
`activate_cp_tab_no_commit` schedules `MATTER_SYNC`, can associate a lead, and can schedule provider-specific raw-data work.
Raw-data workers can subsequently start document work.
Add a narrow case-data-only policy when necessary. Preserve existing providers' default behavior.
Use shared authorization, row locking, activation metadata, and raw-data job creation.
Suppress matter/document sync, document callbacks, lead association, and nightly work for this stage.
Only selected `RAW_CASE_DATA_SYNC` jobs and their runs may change.
Keep unrelated jobs and all existing raw-data run history unchanged.

Preserve first-activation timestamps and actors on reruns or reactivation.
Preserve existing slugs. Treat legacy `inactive=NULL` rows as active on reruns.
Write lifecycle timestamps as UTC in the shared activation and job services.
For naive-UTC database columns, use `to_naive_utc(datetime.now(UTC))` from `common.utils.date_utils`.
Use the same UTC clock for scheduler age and timeout comparisons.
The validation process cannot establish the API or worker's timezone from its own local settings.
Normalize database timestamps through `datetime_utc` and retain strict execution-window checks.
Do not reinterpret historical timestamps without evidence of their writer's timezone.
Apply required activation metadata, including failure-state cleanup and organization-dependent slug behavior, when applicable.
The shared activation service can activate and enqueue work before the worker fetches case data.
A queued request or active row does not prove completed activation with case data.
A failed or incomplete fetch must preserve the known-good dump and report the ordinary job failure state.
Retain complete source output and diagnostics before application writes.
Store only a complete dump, verify its bytes, and attach it through the shared raw-data worker.
Report storage or transaction failure without claiming completion.

## Restrict execution to case data

Verify the authenticated tenant before each source execution.
Use the selected identity and trusted login component. Do not copy credentials or reusable sessions from captures.
Bind authentication to each operation or service. A shared origin does not establish identical authentication headers.
Keep one request and duration budget across retries and authentication recovery.
Budget exhaustion, repeated pages, unresolved truncation, or a failed required resource makes the dump incomplete.
Do not substitute an old dump or a partial response as a successful fresh fetch.

Do not list, download, transform, or index documents.
Do not start matter/document sync, nightly ingestion, backfill, or production execution during local validation.
Resync must use the normal one-record raw-data job. Repeating a standalone fetch is not standard resync support.
Do not add a document provider or document registration for this stage.
Metadata embedded in an attested case-data response can remain in the dump without following file links.
Report any authorized coverage exclusion explicitly.

Preserve the actual Anchor run ID, task ID, actual version, and verified workflow digest.
Verify that the actual version matches the requested pin.
For direct HTTP, retain a capture ID that resolves to the actual request/response manifest.
Retain exact source-output bytes and their hash.
Bind each source execution to the selected external ID and name, native tenant, complete state, observation time, and measured usage.
Keep normalized dump bytes and their hash separately from the source output.
Set `source_execution.dump_sha256` from the executed normalization before application writes.
It must match the per-case `dump_sha256` and the bytes read back from storage.
Save safe execution references and bounded failure codes, including when the entry point suppresses logs.
Keep case values, storage contents, and reusable sessions outside Git and aggregate reports.

## Verify the integration outcome

Capture guarded local snapshots before and after the completed invocation.
Schema-version-2 snapshots cover all selected-provider matter rows, including deleted history, and whole-organization access, document, folder, and settings fingerprints.
They fingerprint non-raw-data jobs and runs separately from typed `raw_data_jobs` and `raw_data_runs` observations.
For inactive discovered targets and their validation resync, run `activation validate-local` with the exact artifacts, source, configuration, execution record, and snapshots.
For direct resync, retain the `validate_local_activation` receipt from its `RawDataValidationPlan` instead.
Retain each selected case's source output and normalized dump at the execution record's absolute paths.
Record its `source_operation_ids`, `dump_sha256`, and `source_execution` from actual execution.
Bind each case to its actual `job_id` and fresh `job_run_id`.
Require `DONE` status for the selected job and run.
Require no child jobs and consistent creation, fetch, completion, and readback times.
An older completed run cannot satisfy a new activation or resync request.
The provenance identity digest covers that case's external ID and name.
Use `AnchorCaseDumpExecution` or `HttpCaseDumpExecution` for its source provenance.
The `readback` record contains `path`, `uri`, and `observed_at` from reading the attached object.
Use the application's raw-data route when available, or read the exact object referenced by the committed row.
A guessed object key or an upload buffer is not a storage readback.

Verify that each selected existing local ID is active with correct activation metadata.
Verify its attached URI and compare normalized dump bytes with the actual storage readback.
Confirm stable IDs, names, visibility, access restrictions, and unchanged unselected matters.
Confirm unchanged access memberships, document, folder, non-raw-data job, and settings observations.
Preserve existing raw-data runs and unrelated raw-data jobs. Allow only the selected jobs and their bounded new runs.
Reconcile matter rows by local UUID. An unchanged deleted row sharing an external ID must not block unrelated targets.
Record queue or trace observations separately because snapshots cannot prove the absence of every transient side effect.
An enqueue, boolean, pointer, stored object without a matter link, or existing dump alone does not complete activation.

Invoke ordinary resync for the same targets with a fresh job run, source execution, readback, and snapshots.
Confirm no duplicate matters, stable IDs, preserved first-activation metadata, and no excluded work.
Retain each run's actual requests, elapsed time, and reported usage. Leave unavailable accounting unknown.
Invalidate the receipt when code, configuration, inputs, source output, normalized dump, or readback bytes change.

Choose focused tests for distinct plausible failures:

- A related-resource failure or repeated pagination token silently produces a successful partial dump.
- A tenant or external-ID mismatch attaches one case's data to another local matter.
- Activation starts document work or changes an unselected matter.
- Missing execution provenance, altered dump bytes, or a stale stored object receives a successful receipt.
- A rerun replaces first-activation metadata or creates another matter.

Run required lint, type, prose, and relevant unit checks.
Run development-helper tests locally. Their exclusion from normal CI is intentional.
Run both codegen commands if public DTOs or enums change.
Validate the canonical and installed skill, then use the README's independent forward-test workflow when warranted.

Inactive discovered targets require normal activation and resync, completed raw-data jobs, active rows, readable dumps, and successful validation.
Active-target repairs require ordinary resync and successful validation with unchanged first-activation metadata. They do not require activation.
After building or changing the case-dump connector, continue with [case-data verification](case-data-verification.md) on an independent random sample.
This requirement includes top-level repairs without a continuation caller or discovery receipts.
When the workflow coordinator or raw-case continuation dispatches this stage, return activation or direct resync validation receipts to that caller first.
Do not select or execute independent verification inside the nested repair action.
The caller dispatches `rerun_verification` after all required repair and sampling dependencies complete.
Add these implementation and validation cases to the development-case exclusions before selecting that sample.
Keep semantic case-data completeness and transport verification independently reviewable. The receipt does not establish them automatically.
Test the connector's mapping from provider output to the selected case, including rejection of another case's output.
The generic validator does not interpret provider-specific identity fields in normalized dumps.
Report code location, checks, activated counts, readback results, rerun outcome, measured usage, and remaining limits.
Provide a reviewer-accessible aggregate manifest with hashes, execution references, and a restricted evidence location.
A local path alone does not give another reviewer access.
