---
name: delete-all-matters
description: Bulk-delete every matter in an Eve organization through the public API, after the user confirms the environment. Use when the user asks to delete, clear, wipe or reset all matters in an org.
---

# Delete All Matters

Bulk-deletes all matters in an Eve org using the public REST API. Lists all matters (paginated), then deletes each one by `externalId`.

## Steps

1. **Get credentials** — if the user hasn't provided an API key, ask for it now.

2. **Confirm environment** — ask which environment to target if not already stated:
   - `staging` → `https://staging.eve.legal/api/v1`
   - `prod` → `https://app.eve.legal/api/v1`

3. **Confirm before deleting** — this is destructive and irreversible. Show the user the target environment and ask them to confirm before proceeding.

4. **Run the script** using the Bash tool:
   ```bash
   python3 "<skill-directory>/delete_matters.py" --api-key <KEY> --base-url <BASE_URL>
   ```
   Use the directory that contains this `SKILL.md` for `<skill-directory>`.
   Add `--dry-run` to list matters without deleting (useful for preview).

5. **Report results** — relay the summary output: matters deleted, skipped (null externalId), and any failures.

## Notes

- Matters with a null `externalId` (created directly in Eve, not via the integration API) **cannot be deleted** through this API — they will be reported as skipped.
- API docs: `~/Code/.claude/docs/staging-api-docs/matters.md`
