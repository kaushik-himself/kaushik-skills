# Normalize a case dump

Start from the exact retained case fetch, its source and tenant bindings, and the corresponding coverage evidence.
Record the existing case schema and run Eve's CRM projection on an attached dump when one is available.
Check which source sections and representative values are missing from that projection.
If the mapping needs new source evidence, follow the inventory workflow for the specific gap before using those fields.

## Implement and exercise the mapping

- Follow `data_ingest/filevine_web/normalize.py` and its versioned dump model as a reference for provider-owned runtime code.
- Use the same normalizer for replay and for the dump that ordinary activation and resync write and attach.
- Preserve exact source evidence separately. Keep page, response, and execution metadata out of the application dump.
- Group scalars under stable paths and collections under named arrays. Preserve native IDs, relationships, dates, amounts, and field meanings.
- Account for every captured section. Distinguish populated, observed empty, and unavailable sections. Report unsupported data and retain the exact source privately.
- Consolidate repeated representations by a verified native key. Preserve repeat occurrences when repeating a value represents a separate source event.
- Reconcile each normalized section against independent checks of source IDs, occurrence counts, and critical values. Include repeat occurrences and page boundaries.
- Run Eve's CRM projection before promotion. Stop promotion if a required section is unavailable or any preservation check fails.
- Keep the last verified dump in service on failure. Document how to replay existing dumps from retained evidence.

## Verify the result

Run the production normalizer against a retained populated fetch. Run it again and compare the normalized bytes.
Build projection expectations directly from retained source fields and per-section coverage. Include representative scalar values, collection counts, and record fields.
For a scalar collection such as tags or IDs, check element values at their expected indices.
Use `null` expectations for critical fields that should be absent from the projection.
For a repeated event, check the source count and fields at both expected output positions.
Use different output paths for the source, normalized dump, and any observed readback.
In the Butler checkout, find the Case-dump normalization section in `src/document_extractor/analysis/integration_factory/README.md`.
Use its reconciliation contract to record the independent comparison and bind the source, candidate, and expectations.
Run `normalization verify-projection` with the reconciliation report.
When an old dump is available, compare it with the same source and create a separate reconciliation report for its bytes.
Run the verifier against that dump with the same expectations. Confirm that it catches the missing data.

For a development activation or resync within scope, read back the newly attached object and pass it to the verifier.
Use the activation receipt to establish that the readback came from the selected matter and run.
Report whether the projection proof used offline replay or a new attachment. Include the independent coverage check in the evidence.
The projection receipt binds the reconciliation report and records projection checks. Use the fetch evidence to establish raw-source identity and availability.

Keep case values and files private. Share aggregate counts and hashes, the code revision, verifier command, and a restricted evidence location.
Validate the skill with the skill-creator validator. Use a retained example to exercise the instructions and the verifier.
