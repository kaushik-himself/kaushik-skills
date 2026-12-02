# Kaushik's skills

Private personal collection of 12 agent skills.
Each skill has one directory under `skills/<name>/`, including its references, scripts, and assets.
The initial import preserves all 90 skill files without changing their contents.

## Catalog

| Category | Skill | Purpose |
|---|---|---|
| Engineering | [adhd](skills/adhd/SKILL.md) | Explore open-ended problems through parallel ideation. |
| Engineering | [review-mr](skills/review-mr/SKILL.md) | Review GitLab merge requests, discussions, and CI. |
| Engineering | [stacked-mrs](skills/stacked-mrs/SKILL.md) | Create and maintain stacked Butler merge requests. |
| Engineering | [reverse-engineer-anything](skills/reverse-engineer-anything/SKILL.md) | Inspect packaged apps, artifacts, and runtimes through REA. |
| CRM | [crm-api-inventory](skills/crm-api-inventory/SKILL.md) | Discover CRM APIs, objects, and fields. |
| CRM | [integration-factory](skills/integration-factory/SKILL.md) | Build and verify Butler CRM integrations. |
| Communication | [kaushik-replies](skills/kaushik-replies/SKILL.md) | Draft replies and comments in Kaushik's voice. |
| Communication | [slack-triage-monitor](skills/slack-triage-monitor/SKILL.md) | Triage Slack asks and prepare attached drafts. |
| Presentation | [response-design](skills/response-design/SKILL.md) | Choose answer formats and visual layouts. |
| Presentation | [dynamic-visual-reply](skills/dynamic-visual-reply/SKILL.md) | Render interactive tables, forms, cards, and reviews. |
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
| `all` | All 12 skills | Already included |
| `engineering` | `adhd`, `review-mr`, `stacked-mrs` | None |
| `crm` | `integration-factory` | `crm-api-inventory`, `reverse-engineer-anything` |
| `communication` | `slack-triage-monitor` | `kaushik-replies` |
| `presentation` | `response-design` | `dynamic-visual-reply` |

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
Do not assume that existing local installations now point here. This setup does not change them.
Coordinate future `review-mr` changes with its `internal-skills` source until you deliberately migrate ownership.
Preserve third-party notices. This collection does not apply a new blanket license to imported skills.

## Existing portability gaps

The import preserves existing behavior, including these known constraints:

- `slack-triage-monitor` contains laptop-specific paths for its state, scripts, Butler checkout, and reports.
- `delete-all-matters` references its previous Claude installation path and local API documentation.
- `adhd` references `SOURCE-SPEC.md`, which the installed source does not contain.
- The integration factory production rollout reference has a location-dependent link. Resolve `docs/anchor-workflow-pins.md` from the Butler checkout.
- REA, Anchor, Slack, GitLab, and other service requirements need separate setup. Installing instructions does not provide those tools or credentials.

Keep credentials, raw evidence, runtime databases, reports, and drafts outside Git.
