# Verify document sync

Run this stage after normal development validation of a new or changed document connector.
Use the same integration-factory verifier and independent random sampling workflow as raw case-data verification.
Standard verification reconciles complete eligible listings and checks original bytes for a bounded sample.
It does not require byte verification for every listed file.
Verification ends when downloads and committed-original byte integrity pass.
Do not wait for preprocessing, indexing, document `READY` status, or job processing completion.
Read the factory README for commands and private artifact contracts.
Use `documents verification-init`, `documents sample-originals`, and `documents verify` through the existing factory CLI.
Use `documents verification-schema` to prepare the rules, reference, selection, and execution artifacts.

## Continue the same integration

Reuse the setup handoff, selected credential reference, authenticated tenant, inventory, connector files, and nonsecret configuration.
Reuse the document store and verified discovery context from [document sync](documents.md).
For standalone verification, use factory setup and inventory before entering this same stage.
Keep credentials in trusted setup and login components. Do not request passwords in chat.

Use the development API, database, and storage for application writes.
Use ordinary authorized document-sync jobs for eligible local matters and their verified native links.
Create missing development prerequisites through existing discovery and activation paths.
For an existing connector, use a scoped identity bootstrap when global discovery claims remain unverified.
Record actual source identities and before/after development snapshots with `discovery validate-local --validation-scope existing_connector_bootstrap`.
Keep the actual discovery plan and its unverified claims. This receipt verifies supplied identities, not provider-wide discovery completeness.
Initialize the document plan with `--prerequisite-kind existing_connector_bootstrap` and that explicit receipt.
The helper rechecks original captures, configuration, source hashes, scope, and local identity observations.
This mode preserves ordinary document listing, binary evidence, download, and storage-readback requirements.
Do not implement a separate uploader, attachment transaction, or document reconciliation path inside the verifier.
Exercise activation or Resync when the requested integration includes their document handoffs.
Observe each handoff's fresh document run and verify its downloads before testing the next entry point.
Retain distinct run references. A reused run cannot prove a fresh Resync invocation.
Wait until the document job leaves `WAITING_FOR_CHILDREN` before requesting a fresh Resync run.
Dispatch cannot start a fresh run from that status, even when the download receipt passes.
Document verification does not enable document work for discovery or case-dump-only verification.

## Reuse independent selection

Require the same complete inspected-case ledger, population evidence, development-case exclusions, and previous-plan exclusions as case-data verification.
Record every case inspected during inventory, implementation, debugging, and validation, including failed reads and inventory holdouts.
Freeze connector files, independent reader files, configuration, inventory, and comparison inputs before selecting verification cases.
Use the existing sampler and retained sample plan. Do not implement another case-selection algorithm.
Resume with the saved seed and selection. Do not redraw after observing a failure.
After a connector fix, keep the failing cases as regression cases and select a fresh independent sample.

Group cases using available listing or configuration metadata before opening their details.
Include known document configurations and coverage features. Preserve unknown grouping metadata explicitly.
Missing inspection history, insufficient untouched cases, or uncovered configurations remain visible limitations.
Do not silently reuse development examples to fill those gaps.

For each selected matter, retain the complete independent listing before selecting files for binary verification.
Use the shared random sampler for file selection, with file type, size, folder depth, and download mechanism as observed coverage features.
Keep file identity, parent matter identity, selection seed, exclusions, and selected file IDs in private artifacts.
Do not replace a selected file with an easier file after a failed or expensive download.
Set the ordinary document plan's `binary_sample_document_ids` from the retained selection.
Keep `sample_document_ids` empty so the ordinary job still syncs the complete eligible listing.
Preserve an explicit empty binary selection. Do not interpret it as a request to read every original.

Set file-count, byte, request, and time limits before transfers.
Carry forward the factory's consumed request and time budgets.
Pass `--remaining-binary-bytes` to guarded original snapshots after subtracting independent downloads and previous readbacks.
Retain budget-limited selected IDs as unverified. Do not replace them with cheaper files.
Stop before exceeding a transfer limit and leave the affected selected files unverified.
An exhausted budget does not make a source file absent or prove its bytes.

## Reconcile complete listings

Traverse all in-scope current folders and pages independently from the connector's fetch plan and normalization.
Reuse trusted authentication and transport clients where appropriate.
Bind listing and download operations to the authenticated tenant and selected native matter or mapped root.
Retain exact source responses, observation times, operation IDs, pagination evidence, execution references, and hashes.
Establish termination and parent coverage. Check provider totals when available.
Distinguish complete empty results from access denial, partial capture, truncation, repeated pages, and failed requests.

Scope the comparison to current eligible files. Retain explicit exclusions and evidence for organization download policies.
Keep archived files, deleted files, and historical versions outside this stage.
Return unresolved source semantics to inventory with the precise gap and retained evidence.
The connector's emitted manifest cannot establish an independent source inventory.

Compare every eligible source identity with the live provider-linked documents for the selected matters and store.
Check native file IDs, current versions, names, folder identities, folder placement, and matter mappings.
Reject missing files, duplicate logical originals, unexpected provider-linked files, and cross-matter identities.
Reconcile by identity. Matching counts alone do not establish coverage.
Keep manually uploaded documents and unrelated stores outside the provider comparison.
Confirm the ordinary run's completed source listing and downloads, then verify committed original bytes for the selected sample.
Keep valid policy placeholders distinct from downloaded originals and verify their evidenced policy disposition.
Source or export incompleteness, missing committed bytes, and mismatched byte hashes prevent successful verification.
The job can remain `WAITING_FOR_CHILDREN` while preprocessing or indexing continues.
A downstream processing failure does not invalidate confirmed downloads and matching committed originals.
Do not verify derivative part readiness, page ranges, or preprocessing and indexing outcomes.

Bracket connector execution with independent source observations.
Capture the final source listing after independent original downloads to detect intervening version changes.
If the source changes, leave the affected comparison unverified rather than attributing the difference to the connector.

## Project native parent relationships

When the provider returns parent IDs instead of full paths, freeze a `topology` rule with record-relative selectors.
The verifier validates original response bodies and pagination before deriving paths in a separate copy.
Retain the original bodies and hashes. Do not add computed paths to captured provider responses.

Set `document_parent_pointer`, `folder_parent_pointer`, and `folder_name_pointer` to the observed native fields.
Map file IDs, names, and version markers through the ordinary section aliases.
Assign parent-ID fields and folder names to their respective section dispositions.
Exclude those raw fields from direct stored-field comparison with a reason that names the topology projection.
Give duplicated parent display names their own reviewed exclusion when the authoritative folder name comes from the folder listing.
The verifier adds document `folder_path` and folder `path` values at their aliased source selectors.
Require absent targets in the original records. The projection does not overwrite native values.

The default `root_policy` retains every folder.
Use `omit_marked_root` only when the provider explicitly identifies a matter root that Eve omits.
Set `root_marker_pointer`, a `root_omission_rationale`, and `root_evidence` bindings to the observed native marker field.
Each binding uses the existing `EvidenceBinding` contract and a complete parsed folder read from inventory.
The current listing must contain exactly one marked root when it contains folders. That root must have no parent.
Every remaining folder must descend from that root.
An empty folder listing remains empty and does not establish populated root behavior.

Use `omit_mapped_root` when a separate source record identifies the selected matter's root folder.
Set `root_operation_id` and the full source-packet `root_id_pointer` to that observed association.
Bind `root_evidence` to the actual association field and record its meaning in `root_omission_rationale`.
Keep this control operation and its fields explicitly excluded from content comparison.
Retain it in `operation_sources`, `pagination`, and the reference's `reads` to validate its original response body.
Set `source_identity_pointer` to the native matter ID in that same validated control body.
The mapped folder must appear in the captured graph. Its parent can lie outside that selected graph.
All other parents must resolve, and all remaining folders must descend from the mapped root.
The verifier also compares mapped root IDs between captures.
An account-root marker does not establish a matter-root association.

Duplicate IDs, cycles, unresolved parents, conflicting paths, and invalid root markers leave topology unverified.
The same projection drives file-sampling features, before/after stability checks, and stored-path comparison.
The capture checks retain original folder totals. The path comparison excludes the single explicitly omitted root.

## Project declared metadata

For numbered listings, use pagination mode `numbered` and freeze `first_page_index`.
Retain `request_page_index` and `request_page_size` on every original `ResponsePage`.
Declare `request_page_index_pointer` and `request_page_size_pointer` within `/query` or `/body` on each numbered rule.
Retain the complete `CaptureRequest` on each `ResponsePage` and the matching request object in its source response.
Keep all request fields except the page index and size unchanged throughout the listing.
Require consecutive page indexes, a constant positive page size, and a final successful empty array.
A short nonempty page does not establish exhaustion. Other pagination modes keep their existing behavior.

Use `metadata_projection` when comparable metadata requires an explicit representation mapping.
The verifier validates original captures before projecting a separate copy. It never changes retained response bytes.
Set `timestamp_version.source_pointers` to inventoried record-relative fields in fallback order.
The first nonnull observed timestamp must contain an explicit offset. The projection serializes it as UTC without a timezone suffix.
Map an absent source alias to `/version` through the document section's `field_renames`.
The projection rejects existing targets, invalid timestamps, and ambiguous timestamps without offsets.
Use `scalar_folders` for an authoritative folder listing that returns strings.
The projection retains every folder, including empty folders, and derives its ID from the selected matter ID and name.
Set `scalar_folders.identity_separator` to the frozen identity separator. The default is `:`.
Folder paths retain the original names. Duplicate names and nonscalar rows invalidate the projection.
Use `folder_path.source_pointer` when an observed null document folder means the matter root.
Set `folder_path.missing_as_root: true` only when provider evidence establishes that omitted folders represent null or unassigned folders.
The default rejects missing fields. Retain the provider evidence with the frozen reference inputs.
Set `scalar_folders.omit_first_empty_root_marker: true` only for an attested native root marker.
This policy removes only the first null or empty-string entry. All named folders remain in scope.
Supply `root_omission_rationale` and `root_evidence`. The verifier adjusts only the root marker's observed count.
The projection maps null to an empty path and preserves strings. Missing fields and other types remain unverified.
Map an absent source alias to `/folder_path`. Do not combine this mapping with native-parent topology projection.
Assign all projection inputs to their inventory field dispositions. Required document and folder identities remain checked.
Use `filename` for a configured preferred-name mapping with an explicit fallback field.
Declare `preferred_pointer`, `fallback_pointer`, `sanitization`, and the reviewed `extension_map` before selecting cases.
The sanitization policy controls line breaks, a literal placeholder, unsafe characters, whitespace, and edge dots.
The projection prefers a nonempty sanitized name, then the original fallback name.
It infers a canonical extension from the fallback first, then from the sanitized preferred name.
It appends that extension unless the selected name already has its exact suffix.
Map an absent source alias to `/file_name`. Existing targets, invalid source types, and unknown extensions leave metadata unverified.

## Verify sampled originals

Independently download each selected file using its native identity and current version when available.
Retain actual complete response bytes in restricted evidence and calculate their length and SHA-256.
Verify content type and any source-provided length or checksum.
Keep a sampled policy placeholder unverified as an original. Do not report it as a confirmed byte mismatch.
Inspect redirects, signed links, and archive entries for their binding to the selected file and version.
HTTP success, a preview link, or metadata alone does not establish original-byte integrity.

Read back each selected document's committed original from `CPDocument.original_uri` in development storage.
The guarded snapshot checks object size with a metadata request before it requests the body.
It pins the current-object body request to that ETag.
Include `readback_storage_requests` in reported request usage, including metadata checks for files that exceed the byte allowance.
Require matching length and SHA-256 against the independent source bytes for that file and version.
For an already split document, compare the parent original. Do not inspect derivative parts as a verification condition.
Rendered previews, converted files, and index artifacts do not replace original readback.
If ingestion transforms the original, establish that transformation separately before claiming byte integrity.

Repeat through the ordinary sync entry point with a fresh listing and run.
Check stable logical document IDs, absence of duplicate mappings, current version handling, and confirmed downloads.
Unchanged source versions may reuse earlier verified source-download evidence when the receipt proves the binding.
The existing validation contract still requires fresh stored-original readback for the selected files.
Without a reliable source content marker, obtain fresh source bytes for each selected file on every run.
A filename, byte count, or storage URI alone cannot establish unchanged content.

## Report standard verification

Use the [verification summary format](verification-summary.md): full status, key gaps, verification summary, then other details.
Produce machine-readable findings and readable views from the same outcome as the factory verifier.
Separate confirmed downloads, confirmed gaps, and unverified scope from downstream processing status.
Report the tested matters, total source files and folders, reconciled identities, selected originals, and originals whose bytes passed.
Keep policy skips, exclusions, empty-only examples, changed sources, and unverified selected files visible.
Do not describe sampled byte checks as byte verification of every listed file.
An empty-only run cannot establish binary-sync behavior. Require a populated original-byte example.

Bind results to the frozen sample plan, connector and reader revisions, exact listing evidence, job runs, and committed original readback.
Keep filenames, case values, raw responses, document bytes, signed URLs, and reusable sessions outside aggregate reports and Git.
Share safe counts, opaque references, hashes, execution references, and the restricted evidence location.
Report actual requests, transferred bytes, elapsed time, and available usage without extrapolating unsupported costs.

Attach both results to the same factory completion report when the request includes raw case-data and document verification.
Incomplete required checks prevent a claim that standard document verification passed.
State that byte checks covered a sample even when every listing identity reconciled.
Preprocessing, indexing, OCR accuracy, extracted-text quality, and search or retrieval quality remain outside this verification stage.
