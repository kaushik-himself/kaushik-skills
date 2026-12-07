# Kaushik's skills

Private personal collection of 14 agent skills.
Each skill has one directory under `skills/<name>/`, including its references, scripts, and assets.
The initial import preserved all 90 skill files. Later commits record changes to these canonical files.

## Catalog

| Category | Skill | Purpose |
|---|---|---|
| Engineering | [adhd](skills/adhd/SKILL.md) | Explore open-ended problems through parallel ideation. |
| Engineering | [aws-sso-prodoperator](skills/aws-sso-prodoperator/SKILL.md) | Check and refresh Eve AWS SSO for ProdOperator. |
| Engineering | [review-mr](skills/review-mr/SKILL.md) | Review GitLab merge requests, discussions, and CI. |
| Engineering | [stacked-mrs](skills/stacked-mrs/SKILL.md) | Create and maintain stacked Butler merge requests. |
| Engineering | [reverse-engineer-anything](skills/reverse-engineer-anything/SKILL.md) | Inspect packaged apps, artifacts, and runtimes through REA. |
| CRM | [crm-api-inventory](skills/crm-api-inventory/SKILL.md) | Discover CRM APIs, objects, and fields. |
| CRM | [integration-factory](skills/integration-factory/SKILL.md) | Build and verify Butler CRM integrations. |
| Communication | [kaushik-replies](skills/kaushik-replies/SKILL.md) | Draft replies and comments in Kaushik's voice. |
| Communication | [slack-triage-monitor](skills/slack-triage-monitor/SKILL.md) | Triage Slack asks and prepare attached drafts. |
| Presentation | [response-design](skills/response-design/SKILL.md) | Choose answer formats and visual layouts. |
| Presentation | [dynamic-visual-reply](skills/dynamic-visual-reply/SKILL.md) | Render interactive tables, forms, cards, and reviews. |
| Presentation | [extract-taste](skills/extract-taste/SKILL.md) | Measure visual references and build editable style canvases. |
| Hiring | [evaluating-take-home-assignments](skills/evaluating-take-home-assignments/SKILL.md) | Review candidate coding submissions. |
| Operations | [delete-all-matters](skills/delete-all-matters/SKILL.md) | Delete matters through the Eve public API after authorization. |

## Structure

```text
skills/          One directory per skill
profiles/        Named subsets for the local installer
sources.json     Dependencies, requirements, source locations, and import hashes
scripts/         Local catalog, validation, and installation commands
tests/           Installer regression checks
```

Profiles belong to this repository's installer. They are not native Codex configuration.

| Profile | Selected skills | Added dependencies |
|---|---|---|
| `all` | All 14 skills | Already included |
| `engineering` | `adhd`, `aws-sso-prodoperator`, `review-mr`, `stacked-mrs` | None |
| `crm` | `integration-factory` | `crm-api-inventory`, `reverse-engineer-anything` |
| `communication` | `slack-triage-monitor` | `kaushik-replies` |
| `presentation` | `response-design`, `extract-taste` | `dynamic-visual-reply` |

## Local use

Python 3.10 or later runs the repository tools without extra packages.
These commands list and check skills without installing them:

```bash
python3 scripts/manage.py list
python3 scripts/manage.py validate
python3 scripts/manage.py validate --check-import
```

Preview a local installation with `--dry-run`:

```bash
python3 scripts/manage.py install --profile crm --dest ~/.agents/skills --dry-run
```

Run the same command without `--dry-run` only when you want to install that subset.
The installer adds required companion skills automatically.
It creates symlinks by default, so edits in this checkout reach those installed links.
Use `--copy` for independent copies.

Select individual skills with repeatable `--skill` arguments:

```bash
python3 scripts/manage.py install --skill review-mr --skill stacked-mrs --dest ~/.agents/skills --dry-run
```

The installer checks every destination before writing anything.
It refuses conflicting files or directories and leaves them unchanged.
It skips an existing symlink only when that link already points to the requested source.
It does not modify Codex settings, register MCP servers, schedule automations, or run skill workflows.
It has no Codex Cloud deployment command.

## Provenance and maintenance

`sources.json` records each installed source location and SHA-256 hashes for the initial import.
The source locations use paths relative to the importing user's home directory.
An unknown upstream revision remains unknown. An import hash identifies the actual copied file.
The private `internal-skills` repository supplied `review-mr`.
The ADHD and REA entries retain their upstream source links.

Edit canonical skills here, validate the change, and commit it.
This repository is the source of truth for all 14 local Codex skills, including `review-mr`.
The `internal-skills` repository records the historical source for that import.
Preserve third-party notices. This collection does not apply a new blanket license to imported skills.

## Local Codex installations

A full installation links each skill under `~/.agents/skills/` to its canonical directory in this checkout.
Existing compatibility paths under `~/.codex/skills/` also link here.
Edit files in this checkout. The symlinks expose those edits to local Codex without another copy step.
Keep this checkout at its current path, or update the symlinks after moving it.

The migration stores previous directories and symlinks under `~/.codex/skill-backups/`.
Each timestamped backup includes a manifest with the original paths and replacement targets.
The migration preserves Claude installations and the historical `internal-skills` checkout.
It does not change Codex Cloud.

## Existing portability gaps

The import preserves existing behavior, including these known constraints:

- `slack-triage-monitor` contains laptop-specific paths for its state, scripts, Butler checkout, and reports.
- `delete-all-matters` references local API documentation. Its script command uses the directory containing the loaded skill.
- `adhd` references `SOURCE-SPEC.md`, which the installed source does not contain.
- The integration factory production rollout reference has a location-dependent link. Resolve `docs/anchor-workflow-pins.md` from the Butler checkout.
- REA, Anchor, Slack, GitLab, and other service requirements need separate setup. Installing instructions does not provide those tools or credentials.

Keep credentials, raw evidence, runtime databases, reports, and drafts outside Git.
