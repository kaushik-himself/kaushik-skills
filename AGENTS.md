# Personal skills repository

Keep one canonical directory per skill under `skills/<name>/`.
Read the target skill before editing its instructions or supporting files.
Preserve unrelated skills and installed copies.
Do not install skills or change connected environments unless the user requests that action.

Update `sources.json` when adding skills or changing dependencies.
The `import_files` entries record the initial import. Do not refresh them after ordinary edits.
Record upstream origins and revisions when known. Do not invent authorship or revision information.
Keep credentials, captures, runtime state, reports, and reply drafts outside this repository.
Preserve bundled license and attribution notices.

Validate repository changes with:

```bash
python3 scripts/manage.py validate
python3 -m unittest discover -s tests
```

Use `validate --check-import` to compare the skills against their initial import.
Run secret scanning before pushing when a scanner is available.
