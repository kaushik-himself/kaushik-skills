# Sync documents for selected active matters

Use this stage when the user requests document sync. Read the factory README for the commands and artifact contracts.
After implementation validation, run [document verification](document-verification.md) through the same integration-factory verifier.
Use standard verification: reconcile complete listings and verify a bounded independent sample of originals.
Complete verification after confirming downloads and committed-original byte integrity.
Do not wait for preprocessing, indexing, document `READY` status, or job processing completion.
Use a document-enabled setup handoff with the verified connection and the current inventory.
Keep the original discovery inputs when the document scope or inventory changes.
Bind the target organization, CRM provider, document store, and native tenant to the verified discovery context.
Check the selected local matter IDs and corresponding external IDs against the discovery evidence and current rows.
Each target must be an eligible, visible, active matter that the actor can access.
Reject missing, conflicting, hidden, inactive, closed, and deleted matters. Reject leads and case-dump loader stubs.
Require explicit matter selection. Treat an empty selection as incomplete.
When the request includes lifecycle-triggered sync, use the guidance below.

## Assess source evidence

Initialize the plan with `documents init` and verify its evidence with `documents assess`.
Select the matter's document listing and metadata operations, including each folder or cursor request, and the binary download operations.
Bind each claim to retained source evidence and the request parameter, response pointer, or recipe mechanism the connector will use.

- Verify that the authenticated tenant and selected external matter or mapped root constrain the listing and download.
- Account for every in-scope folder and page. Verify termination and distinguish complete empty results from denied, failed, or truncated listings.
- Establish stable file and folder IDs, parent relationships, and display names. Record any stable change marker the source supplies.
- Verify how listing metadata binds the file ID and any change marker to the binary response. Observe representative successful binary bytes.
- For redirects, signed links, or archives, verify the handoff, read destination, and binding to the original file ID and any change marker.

Inspect content type, expected byte count or checksum when available, and body completeness.
Retain a digest of the actual binary bytes. A metadata response, preview link, or successful status does not prove file contents.
Scope this stage to current files. Exclude archived files, deleted files, and prior versions.
Record explicit exclusions and the organization download policy. A connector limit or incomplete listing cannot certify the remaining files as absent.
If evidence is missing, save the scoped inventory gap and invoke `crm-api-inventory` with the same handoff and selected connection.
Include the selected matter scope and precise unanswered claims. Rebuild affected bindings if the inventory changes.

## Implement the normal sync path

Read the integration and worker `AGENTS.md` files before implementation. Keep provider code outside `analysis/`.
Use `AbstractDmsSync` in `integrations/common/dms_sync.py` and the provider's normal DMS configuration, authentication, and factory.
Implement bounded listing and streamed downloads. Follow the shared file eligibility, size, timeout, and retry policies.
Carry the provider's external file IDs and current version markers through the shared document reconciliation path.
Reject incomplete or repeated pagination before authoritative reconciliation. A failed read must preserve known-good local documents.
Keep one deadline and request/byte budget across pages, downloads, and retries. Fail closed at a configured validation limit.
For archives, verify each accepted entry's identity and integrity before reconciliation.
Keep signed links, raw names, document bytes, and reusable identity material in restricted files or the trusted transport.

Use the ordinary user-authorized per-matter sync entry point and the shared worker for the selected store.
Start with `services/llm_service/cp_integration/routes.py` and `workers/tasks/integration_tasks/matter_sync.py`.
Follow the provider's real dispatch path. Use a document-scoped job where one exists.
Check what the entry point and worker will run, including CRM metadata sync, other mapped stores, and raw-data callbacks.
Limit the selected execution to document sync. Preserve the discovery and case-dump-only entry points and the other providers' behavior.
Keep the ordinary shared processing path when normal sync uses it. Processing outcomes remain outside document verification.
Exclude metadata refresh, case dumps, lead association, unrelated stores, nightly work, and backfill from this stage.
Before writes, verify the localhost API, development database and storage, configured organization prefix, and actor access.

For a job with heartbeats, recover abandoned runs even when the worker exits without a completion callback.
Recheck the heartbeat age and current run before marking a run stale. Keep recent and superseding runs active.
Give the next ordinary request a fresh run ID. Reject late heartbeats and results from the retired run.
When the matter link changes or run validation is unavailable, stop the batch before its next provider transfer.
Recheck the run before writing bytes. Treat a failed check as a job failure without charging a file retry.
Report a safe, actionable job failure. Retain the IDs already handed to indexing.

## Trigger document sync after activation or resync

Use this mode only for providers whose requested activation or resync includes files.
Use the dumper wiring and ordinary entry points in [activation](activation.md).
Apply its document-suppression rules and tests only to case-dump-only mode.
The case-dump-only validator rejects document work. Use the document receipt and record the case-dump outcome separately.
Follow the Filevine Web handoff. The case-dump worker requests document sync after attachment and before it reports completion.
Use the existing document job for the same matter.
Validate the current dump run and matter link together before the service accepts the request.
Check the provider, document configuration, and organization policy during the same operation.
Reuse job deduplication and accept each case-dump run's handoff at most once.
Keep the case-dump result independent of optional document configuration and document sync failures.
Keep discovery, recurring imports, and other providers outside the requested lifecycle change.

Exercise activation from an inactive matter. Then exercise Resync on the active matter.
For each entry point, observe the attached dump and the document run requested by the worker.
Verify that a superseded run or a changed matter link cannot start document sync.
Verify job and matter identity, confirmed downloads, and stored originals using the checks below.
Verify activation's downloaded originals before testing Resync. Retain distinct runs to prove the second invocation started fresh work.
Wait until the document job leaves `WAITING_FOR_CHILDREN` before requesting the next run.
A download receipt can pass while downstream processing still prevents a fresh Resync job.
Record whether binary verification used live source data or a fixture.

## Verify first sync and rerun

Capture guarded before and after snapshots for each invocation, using the artifact contract in the factory README.
Bind the handoff, inventory, plan, discovery receipt, exact connector source files, and nonsecret configuration before executing.
Retain actual listing and download evidence with the matter, file identity, any version, and observation time.
Save the exact complete listing output and emit the normalized manifest from that connector execution.
Configure the raw field mapping in the evidence configuration. Compare every listed file and folder with the exact source.
For Anchor, keep the run ID, task ID, actual task version, and verified workflow digest. Verify the version against the pin.
For direct HTTP, retain the request and response capture manifest reference. Keep source data outside aggregate reports.

Confirm the ordinary run's completed source listing and downloads. Bind the new run to the selected matter and invocation window.
The job can remain `WAITING_FOR_CHILDREN` while preprocessing or indexing continues.
Downstream processing failure does not invalidate confirmed downloads and matching committed originals.
Source or export incompleteness and missing committed bytes still prevent successful download verification.
Resolve the selected matter's association through the direct document link or `CPDocumentMatterMapping`.
Capture the committed `CPDocument.original_uri`.
For each sampled original, read the object from that URI.
Compare readback length and SHA-256 with the provider bytes accepted for that identity and version.
Use original file bytes for the comparison. For an already split document, read the parent original.
Do not check derivative part readiness or page ranges.
Rendered previews and index artifacts have different roles.
If shared ingestion legitimately transforms the original, establish the source-to-stored transformation separately before claiming byte verification.
Reconcile the complete eligible listing against live document IDs, folder IDs, provider versions, and matter mappings.
Record observed empty listings and evidence of policy skips. Require a populated example with original-byte readback to verify binary sync.
An invalid or oversized placeholder can show a policy skip. A passing sampled or skipped-file receipt does not certify whole-matter sync.

For a policy placeholder, require a matching policy decision and no served original.
Keep policy skips distinct from confirmed downloads and original-byte matches.

Record the complete listing and the exact sampled files. Reuse the verifier's independent random sampler outside the runtime connector.
A sampled receipt supports a claim about those verified files and the listing from that run.
Issue a receipt when listing reconciliation and sampled committed-original byte checks pass.
Do not use preprocessing, indexing, or document readiness as acceptance conditions.

Run `documents validate-local` against the exact execution artifacts and snapshots.
Confirm that matter IDs and first-activation metadata remain stable. Check that unrelated matters, mappings, and jobs stayed unchanged.
Record queue or trace observations for excluded side effects that snapshots cannot detect.
Repeat through the same normal entry point. Verify a new run, fresh source listing, original-byte readback, stable IDs, and absence of duplicate mappings.
Unchanged files may reuse earlier binary evidence when the fresh listing proves their version is unchanged.
Without a stable marker, require a new scoped download and matching committed original on each run.
Apply this binary freshness requirement to the selected files. Reconcile metadata for every eligible file in each tested matter.
Report `versionless_fresh_download_required` if the ordinary worker skips the transfer.
Run focused checks for missing or repeated pages, cross-matter identity, invalid or partial binary responses, and stale or altered readback.
Simulate a failed or interrupted attempt. Check that it produces no successful receipt.

For a heartbeat job, stop a worker without a completion callback. Observe stale-run recovery and retry through the ordinary entry point.
Check that a recent heartbeat prevents recovery and that the retired run cannot write or finish.
Inject a lost matter link and an unavailable run check after a successful batch.
Verify the user-facing error, retained accepted document IDs, stopped transfers, and unchanged file attempt counts.
Invalidate receipts after changes to the bound inputs, source files, configuration, source output, or readback.

Run the required repository checks and validate the canonical and installed skill. Use the README's independent forward-test procedure when warranted.
Report the code revision, selected scope, files listed and synced, skips, readback, rerun, measured usage, and remaining coverage gaps.
Provide a reviewer-accessible aggregate manifest with hashes and execution references, plus a restricted location for sensitive evidence.
Keep fixture execution distinct from live provider validation. Only a successful live provider run supports a live integration claim.
