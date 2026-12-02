# Verify raw case data

Verify the built connector against independent CRM reads on cases that inventory and implementation did not inspect.
Run this stage after normal development validation of a new or changed case-dump connector.
For a standalone request, start with factory setup and inventory, then use the same verification workflow.
Read the factory README's case-data verification section for commands and artifact contracts.
The helpers validate retained evidence. The executing agent runs source reads and the connector through the existing factory paths.

## Continue the same integration

Reuse the setup handoff, explicit credential selection, authenticated tenant, inventory, connector files, and nonsecret configuration.
Record all cases inspected during implementation, debugging, and local validation as development-case exclusions.
Include failed attempts and partial reads. A case inspected unsuccessfully still cannot enter the independent sample.
Keep existing activation and resync receipts. They establish execution and attachment behavior, not business-data completeness.

For standalone verification, reuse an authorized setup handoff when available.
Otherwise, invoke the factory's interactive setup command to collect CRM credentials and organization details through trusted prompts.
Select among existing credentials or enrolled identities explicitly.
For an existing application OAuth connection, use unattended setup with the selected provider, organization, and auth provider.
Pass `--application-api-base` through a trusted loopback connection. Setup verifies application metadata without exporting credentials.
Use the trusted token issuer for subsequent source reads. Keep refresh credentials in its existing auth component.
Verify authentication and the CRM tenant before inventory or case reads.
Use the same provider and organization through setup, inventory, selection, and verification.
Do not ask for passwords in chat or create a separate credential store.

Standalone verification produces fresh connector output in development storage.
It does not substitute an existing stored dump for a fresh connector run.
When local matter rows or activation prerequisites are missing, use the existing factory discovery and activation stages.
For an existing connector, seed standalone dev targets through the shared identifier service with source identities and no DMS arguments.
Create active targets for resync and verify that bootstrap creates no synchronization jobs.
Validate their normal resyncs with `RawDataValidationPlan` and `validate_local_activation`.
Record each case's `started_at` and `completed_at` from its actual integration job run.
Bracket each case interval with its independent source reads and storage readback.
Bind the receipt to the frozen selection, guarded snapshots, exact job runs, captured output, and independent storage readback.
Keep CRM operations read-only. Use only the selected development organization for application writes.
Do not start document downloads, structured CRM sync, nightly work, backfill, or production writes.
Embedded metadata can remain in the attested case-data response without following document links.

## Freeze inputs and select cases

Declare `key_casing: snake_to_camel` when storage changes source property casing recursively.
Use explicit field renames for other mappings. Preserve source values and types.
Declare `canonical_references` when storage retains an expanded source entity once and stores shallow links elsewhere.
Bind each rule's `entity_type` and `schema_reference` to the exact documented entity schema.
Retain that schema with the independent reader sources before selecting cases.
Set `source_pointer` relative to the section value or record. Use `*` for variable array positions.
Set `canonical_pointer` from the complete dump root and choose `canonical_kind: value` or `records`.
Declare typed native identity components in `identity_pointers` and corresponding local link components in `link_identity_pointers`.
Use an empty link identity pointer for scalar native-ID links.
Apply the rule's casing, renames, and reviewed field exclusions relative to the canonical entity.
The enclosing section's mapping determines the local link path.
Check the local link identity separately, then compare source properties against the matching canonical entity.
Keep new properties visible even when inventory samples did not contain them.
Missing inventory dispositions leave verification incomplete unless the frozen rules explicitly exclude that field-coverage work.
Missing links, wrong links, and confirmed missing canonical records remain gaps.
Invalid or ambiguous reference identities leave the affected comparison unverified without derivative missing-field findings.
Compare null references locally. Preserve association cardinality and case-owned records.
Do not infer reference types from field names or schema prefixes, or exclude an entire expanded entity.

Declare `nested_collections` for relationships that require identity matching within each parent record or value.
Bind the source and dump paths to schema evidence for the complete same relationship.
Declare item identities, field mappings, and ordering. Include role or assignment identity when actor identity is insufficient.
Use `nullable_object` explicitly for a null-or-single-object representation. Keep missing values distinct and preserve every source member.
Duplicate or invalid identities leave matching unverified. An observed count mismatch remains a gap.
Count a missing relationship separately for each parent. Canonical entity deduplication does not collapse relationships.
Retain nested source counts. Empty-only or unobserved collections do not establish populated coverage.
Declare child collection or reference mappings inside their containing item mapping. Selectors cannot overlap at the same level.
Keep provider-specific assignment modes in the provider mapping. Do not infer plural/singular equivalence or group membership from field names.
Read the README's nested collection contract for pointer scope, scalar identities, and representation options.
Retain newly captured assignment fields through normal connector paths. Existing dumps require an ordinary full resync to gain omitted fields.
Declare intentional scope through operation, section, and field exclusions before selecting cases.
`FieldDisposition.exclusion_reason` affects comparison and scoped source stability. Keep identity checks for the remaining scope active.
Set `unmapped_fields_exclusion_reason` only when the selected phase excludes fields absent from the frozen inventory.
Retain their diagnostics and reasons. Configure deferred contact values and contact notes in the run's rules, without provider-wide defaults.
Record intentional exclusions separately from `coverage_limitations`, which describes unresolved required checks.

Declare `empty_value_omission_reason` on each mapping that permits absent dump keys for source `null` or `[]`.
Complete evidence then produces a `representation_difference` diagnostic instead of a confirmed data gap.
The default remains strict. Zero, false, empty strings, empty objects, and populated records remain strict.
The policy does not equate null with an empty array. Failed or incomplete source evidence remains unverified.
Matching empty collections contain zero missing records. Empty-only samples leave populated behavior unexercised.
Read the README's scope and empty-value contract before applying these policies.
Record unresolved comparison scope in `coverage_limitations`. These reasons prevent a passing report.

Require the inventory's complete inspected-case ledger for the selected provider, organization, and native tenant.
The ledger must include every explored case, inventory holdout, failed attempt, and case inspected through replay or scripts.
A sample manifest alone does not establish a complete ledger.
Missing or unattributed inspection history leaves independence unverified. Do not reconstruct a success claim from selected samples.

Build the eligible population from complete account-scope listing evidence within the selected handoff.
Use known matter types, templates, configurations, populated sections, and large collections to define representative groups.
Use listing or configuration metadata for grouping. Do not inspect candidate case details before selection.
Keep unknown grouping metadata explicit.

Freeze the inventory, connector files, independent reader files, configuration, population, comparison rules, and development-case exclusions before drawing the sample.
The helper records their digests and randomly selects cases without replacement within the representative groups.
Exclude all inspected inventory cases, development cases, and samples from supplied previous verification plans.
Use the configured sample target and maximum within the remaining request and time budgets.
Do not reset those budgets when moving from inventory to verification.
Insufficient unused cases or budget leaves a visible coverage limitation. Do not silently reuse an excluded case.

Keep the saved population, exclusions, groups, random seed, and selected IDs in private artifacts.
Resume from the saved plan and sample. Do not redraw a more favorable sample after a failure.
When code, configuration, inventory, or comparison rules change, retain the previous plan and select a new independent sample.
Cases used to diagnose or fix a failure become regression cases.
Label comparisons of saved cases after a mapping change as retrospective replays. They do not establish fresh independent verification.

## Execute and compare

Use the normal activation or raw-data resync entry point for each selected existing local matter.
Observe fresh completed `RAW_CASE_DATA_SYNC` jobs and read back the attached storage objects.
Preserve existing activation metadata and the last verified dump when a fetch fails.
Do not implement a separate attachment, upload, or activation transaction in the verifier.

Collect independent source evidence before and after the connector fetch for the same cases and tenant.
Use the inventory's observed read operations.
Reuse trusted authentication and HTTP clients when appropriate.
Keep expected records and source traversal independent from the connector's fetch plan and production normalizer.
Retain original response bytes, pagination evidence, observation times, actual execution references, and hashes.
Use `operation_sources` to bind original response bodies to inventory operations.
Bind each field disposition to a source selector that reaches the field.
Retain each original response body separately and supply its page evidence in `before_reads` and `after_reads`.
Use observed pagination semantics to choose single-response, cursor, or reported-total verification.
Do not choose single-response verification merely because the capture contains one page.
Include every expected case-data section in the frozen comparison rules.
Account for every inventory operation and successful response field with a comparison disposition or explicit exclusion.
Return unresolved source semantics or missing operations to inventory with the exact gap and retained evidence.

Compare source identities and content against the stored dump readback.
Check native IDs, parent ownership, record multiplicity, field presence, types, and values.
Apply only explicit field mappings and reviewed exclusions from the frozen rules.
Preserve missing, null, empty, zero, and false as distinct observations.
Record missing sections, fields, and records separately from access failures or incomplete captures.
Account for all pages, source totals where available, repeated pages, and truncation.
A successful empty response does not establish populated behavior.

Bracket the connector fetch with independent source reads and retain both execution references.
Changed in-scope source data leaves the affected comparison unverified.
Retain original artifact and response-body hashes for integrity, and separate before/after scope hashes for source stability.
Changes confined to excluded fields do not invalidate the remaining comparison.
A confirmed omission remains a finding while its cause is unknown.
Do not change comparison rules merely to hide a difference.

## Report the result

Use the [verification summary format](verification-summary.md): full status, key gaps, verification summary, then other details.
Produce the machine-readable report and its Markdown and HTML views from the same verification outcome.
Separate completed execution from verification success.
Report `verdict: fail` for confirmed gaps, `inconclusive` for remaining unverified coverage, and `pass` otherwise.
Show valid empty comparisons and unexercised populated coverage separately. An empty-only sample does not establish data loss.
Keep representation diagnostics and intentional exclusions separate from confirmed missing-data counts.
Show confirmed gaps and unverified scope together when both occur.
Keep empty-only, unavailable, truncated, failed, and explicitly excluded sections visible.
Unknown totals remain unknown. Do not present a sample percentage as provider-wide completeness.
Separate missing business records, field occurrences, and distinct field paths in counts.

Bind the report to the frozen plan, fresh execution, exact evidence bytes, and stored readback.
Keep case values, credentials, reusable sessions, and raw payloads outside Git and aggregate reports.
Share aggregate findings, hashes, execution references, and a restricted evidence location.
Report the observed gap, affected scope, source and dump field paths, evidence, and next action without requiring a proven code cause.

Attach the result to the factory completion report.
Unresolved required checks prevent a claim of verified raw-data coverage.
Successful helper checks do not establish undiscovered provider surfaces or configurations outside the tested scope.
Report findings for review. This stage does not automatically change connector code or create fix MRs.
