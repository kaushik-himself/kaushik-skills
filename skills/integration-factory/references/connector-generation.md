# Generate a discovery connector

Use this reference when implementing a discovery plan that passed assessment.
Inspect current code before choosing the smallest integration surface.
Existing connector behavior is an implementation reference, not evidence of the new CRM's API behavior.

## Repository touchpoints

Paths below are relative to `src/document_extractor`.

| Concern | Existing implementation |
| --- | --- |
| CRM contract and listing result | `integrations/common/crm_sync.py`: `AbstractCrmSync`, `ListMattersResult` |
| Identity and provider types | `integrations/common/api_types.py`: `CPCrmArgs`, `CPExternalMatterIdentifier`, and `integrations/common/enums.py` |
| Provider config and auth registration | `integrations/<provider>/crm_config.py` and `integrations/registry/{auth,crm_config}.py` |
| CRM construction | `workers/tasks/integration_tasks/utils/crm_sync_helpers.py`: `get_crm_sync` |
| Browser identity and lane reuse | `integrations/anchor_browser/` and `workers/tasks/integration_tasks/utils/auth_helpers.py` |
| Existing read-only browser discovery | `integrations/filevine_web/crm_sync.py`, `anchor_tasks.py`, and its pinned workflow |
| Existing direct web API client | `integrations/neos_web/client.py` and `crm_sync.py` |
| Local identifier persistence | `services/llm_service/cp_tab/service.py`: `batch_sync_external_matter_identifiers` |
| Organization matter settings | The identifier service's `_discovered_matter_visibility` and `InternalTabCreateConfig` path |
| Configuration API, when required | `services/llm_service/cp_integration/routes.py` |

Create only the types, registration, and invocation needed for discovery.
The registry modules mainly import classes. The worker helper constructs the actual CRM client.
Do not introduce DMS registration, document jobs, case-dump runners, or backfill tasks for identity discovery.
Runtime code must not import `analysis.*`. The factory helpers and retained evidence are development tools.

The existing `AbstractCrmSync.get_matter()` contract treats `None` as a deleted matter.
For an initial-only connector, raise an explicit unsupported-operation error instead of returning `None` from an unimplemented method.
Discovery persistence must never infer deletion or closure from an absent row.
An incomplete listing must not enter a path that closes unlisted matters.

## Generated behavior

Use account-wide open-record filters from the attested recipe.
Exclude archived and deleted records with the verified mechanism, including when the provider separates their namespaces.
Keep IDs stable and names deterministic.
Use configured tenant, origin, field, and status bindings when they differ between firms.
Do not embed sample matter IDs, organization IDs, credential values, or firm-specific status labels in runtime code.
Keep sensitive examples outside Git and use synthetic fixtures in automated tests.

Validate tenant identity against the selected connection before accepting a listing.
Preserve complete pagination, duplicate detection, and termination checks in the generated client.
Raise on authentication failures, malformed rows, inaccessible pages, and unexplained truncation.
Accept an empty listing only when the observed response establishes a complete eligible set.
Do not substitute a partial list or a cached sample after an error.

Use current integration guardrails for timeouts, retries, metrics, and structured logs.
Keep one request and time budget across retries.
Authentication recovery and vendor retries can restart an entire browser workflow.
Disable those restarts or carry the remaining budget into them. Include earlier attempts in reported usage.
Record operation counts without logging response values or reusable session material.
Reuse the trusted authentication mechanism rather than copying tokens from retained captures.
Read `integrations/AGENTS.md` before implementing client calls.

## Execution evidence

Preserve the actual transport execution reference when parsing its result.
For Anchor, retain `run_id`, `task_id`, actual `task_version`, and the verified workflow digest.
Check that the actual task version matches the requested pin before accepting the listing.
The selected task pin identifies intended code. It does not identify the execution that returned a listing.
For direct HTTP, retain a `capture_id` that resolves to a request/response capture manifest, not an arbitrary label.
Keep the exact source output privately and hash its bytes before normalization.
For Anchor, retain the exact `result_json` UTF-8 bytes without reserialization.
Bind the normalized identity digest, observed native tenant, completeness, and usage to that output in `source_execution`.
Keep the mapping from provider output to identities in ordinary connector code.
Retain source output and safe execution diagnostics before application writes.

Preserve bounded failure codes and execution references without logging case values, credentials, or reusable session material.
If an entry point suppresses shared logs, write safe diagnostics to an explicit private artifact before exit.
Do not discard the only execution reference when converting a transport result into a provider model.

## Initial-only persistence

Require a localhost destination and the selected local organization before any application write.
Read the organization's discovery and matter settings through existing application code.
Respect `discovery_disabled`. Report it as a local configuration obstacle without changing the setting silently.
Apply visibility and other creation defaults through the normal matter creation path.
Explicitly create each new matter inactive.
Do not reactivate or deactivate an existing matter on a rerun.
Preserve existing provider links and report conflicting identifiers.
Conflict lookups must include soft-deleted rows. Normal ORM queries hide them.
Reject ambiguous matches explicitly. Do not silently choose a live row over a deleted match.

Call `CPTabService.batch_sync_external_matter_identifiers` with `initial_import_only=True` through an organization-scoped session or the existing application boundary.
Submit ordinary `CPExternalMatterIdentifier` objects with `create_as_inactive=True`.
Keep each request within `CPBatchSyncExternalMatterIdentifiersDto`'s item limit and inspect every returned result.
The initial-only service policy preserves existing rows and suppresses automatic lead association and its follow-ups.
The service owns creation defaults, visibility, email mapping, vectorstores, and identifier conflicts.
Do not copy those policies into a provider CLI or call low-level creation helpers there.
Keep evidence capture, local guards, and result reconciliation in the factory entry point.
The batch service commits internally. Reacquire transaction-local locks before each later batch.
`LLMServiceContext` caches database modes. Use a separate scoped read-only session for verification after write batches.
Report rejected items and retain successful batch results before exiting a failed import.
Verify that the selected path cannot start activation, raw-data, document, resync, or nightly work.
The ordinary matter-discovery orchestrator also schedules work and can close absent matters. Do not invoke it without an initial-only guard.
Compare existing active states before and after validation rather than changing states merely to prove preservation.

## Meaningful validation

Choose tests for distinct plausible failures in the generated code:

- The list silently stops after its first page or repeats a continuation token.
- The selection imports archived, deleted, or closed records.
- Missing identity fields or a tenant mismatch produce apparently valid matters.
- An incomplete listing closes a stored matter or starts downstream work.
- A repeated import duplicates matters or changes existing activation state.
- Shared identifier persistence updates an existing row or automatically associates a lead during initial-only discovery.
- Missing execution provenance or changed source-output bytes still receive a successful validation receipt.

Combine checks when one scenario covers the same failure mechanism.
Run the required lint, type, prose, and relevant unit checks.
Run development-script and skill checks locally. Their exclusion from CI is intentional.
Run both codegen commands when public DTOs or enums change.
Check the local write path with the generated connector and inspect the committed rows afterward.
Distinguish successful source listing, local persistence, and completed verification in the validation record.

Bind verification to the reviewed implementation and inputs with revision or file digests.
Also bind the actual transport execution and retained source output. File hashes alone do not establish execution provenance.
Retain the local endpoint, organization, settings evidence, counts, identifier reconciliation, and downstream-job observations privately.
A raw case list contains sensitive evidence.
Provide a reviewer-accessible aggregate manifest with code revision, execution references, hashes, results, and a restricted artifact location.
Keep case values and credentials out of that manifest. Local paths alone do not give other reviewers access.
