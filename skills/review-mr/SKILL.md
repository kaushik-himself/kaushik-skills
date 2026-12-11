---
name: review-mr
description: Review a GitLab merge request end to end. Use when the user provides an MR number, GitLab MR URL, or source branch and asks for a review, approval assessment, findings, or feedback. Resolve the exact project and MR revision, inspect discussions and exact-head CI, run only focused or CI-uncovered checks, attribute failures against the target base, and report findings with evidence. Never post, approve, publish, or otherwise mutate the MR without explicit user permission.
---

# Review GitLab MR

Perform an evidence-backed review of the exact MR revision. Treat the diff as the review scope, repository instructions as the standards, and executable checks as evidence.

## Safety

- Do not post comments, draft notes, approvals, reviews, labels, or status changes without explicit user permission.
- A request to review is not permission to mutate GitLab.
- When the user asks to post comments, publish them if their content and placement are clear. Ask only when you lack confidence or need details before posting.
- A request for draft comments permits unpublished notes only. Approval requires a separate explicit request.
- Run checks in an isolated worktree or temporary clone at the MR head. Do not change the user's active checkout.
- Never use the current checkout's files as MR-head context unless its `HEAD` equals the MR `head_sha`.

## 1. Resolve the exact MR

Accept an MR URL, an MR IID/number, or a source branch. If the project or MR remains ambiguous after inspecting the current repository and remotes, ask for the missing identifier.

Resolve and retain:

- target project ID and `path_with_namespace`
- MR IID and web URL
- title, description, author, source and target projects/branches
- `base_sha`, `start_sha`, and `head_sha`
- changed-file metadata, including `old_path`, `new_path`, rename, deletion, generated, collapsed, and `too_large` flags

Use project-qualified API calls. Do not reduce a supplied MR URL to a bare IID and query whichever repository happens to be current. Verify that API metadata, the MR URL, and the fetched Git revision all identify the same project and `head_sha`.

Fetch every page of changed-file data. If GitLab reports an overflow, collapsed diff, or `too_large` file, obtain the missing comparison from the exact Git objects. Record any content that remains unavailable as a review limitation.

## 2. Materialize the immutable comparison

Fetch the target project's MR head ref and target/base objects. Verify the fetched head equals `head_sha`. Prefer an isolated worktree at `head_sha`; use a temporary clone when the local repository does not match the target project.

Read changed files from immutable revisions:

- new context: `git show <head_sha>:<new_path>`
- old context: `git show <base_sha>:<old_path>`
- delta: `git diff <base_sha>...<head_sha> -- <paths>`

Use both paths for renamed files. Never substitute files from an unrelated local branch.

Create a change inventory before reviewing: changed components, generated files, migrations, schemas/DTOs, public APIs, dependencies, security boundaries, and tests.

## 3. Establish intent and repository rules

Read:

- the MR description, linked issue/specification, and any attached screenshots or recordings
- commit list when it clarifies intent or scope
- repository and path-scoped `AGENTS.md` / `CLAUDE.md`
- existing MR discussions, especially unresolved threads
- approval state, latest pipeline, failed jobs, and relevant job logs

Summarize the intended behavior and identify the change category. Ask a question only when missing intent would materially change the correctness assessment. Do not duplicate an existing unresolved comment; reference it in the report instead.

Treat repository-specific rules as conditional. Apply Butler conventions such as RLS, DTO codegen, Pydantic base classes, and global-role separation only when the target repository or scoped instructions require them.

### Butler review guidance

For `butlerinc/butler`, read the root `REVIEW.md` with `git show <base_sha>:REVIEW.md` before reviewing. Follow the guide to load `learnings/general.md` and every segment that matches the full MR diff. Read those files at the same `base_sha` so the MR cannot change the rubric used to review itself. If a guide or learning file is unavailable, record the gap and continue with the available guidance.

Use the `Catch` rules during inspection. Use `Don't flag` to drop or reframe matching candidates during validation. Use `Severity calibration` to assign finding severity. Apply the learnings within the existing review scope, evidence requirements, and approval criteria.

## 4. Review the introduced change

Read the full diff once before writing findings. Then inspect every changed file in full at `head_sha` and compare relevant code at `base_sha`.

Review for:

- correctness, edge cases, state transitions, concurrency, and error propagation
- authentication, authorization, injection, secrets, and data exposure
- API, database, transaction, migration, query, and index correctness
- compatibility, serialization, generated artifacts, and dependency changes
- tests that protect distinct plausible regressions
- type safety, dead code, unnecessary complexity, naming, and scope
- existing utilities or abstractions that should be reused

Apply `code-review-principles` as a supplemental rubric when it is available. Keep final findings organized by severity and evidence, not by principle.

### Scope rule

Report a finding only when the MR introduces it, worsens it, or makes it reachable. Compare the same behavior at `base_sha` when uncertain. Do not block the MR on unrelated pre-existing code. Put a pre-existing observation under limitations only when it prevents verification of the change.

### UI changes and screenshots

Whenever an MR includes user-facing UI changes:

- Check the MR description and discussion notes for attached screenshots or recordings (such as `/uploads/...` images or visual captures of the affected UI flows and states).
- If screenshots are present, download and inspect them when readable, verifying them against the diff and expected UI states (copy, layout, interactive/empty/error states, and permissions or edge-case states). If attachments cannot be downloaded or read, record that under `## Limitations`.
- If screenshots are missing for user-facing UI changes—or key states or flows are omitted—explicitly flag the missing screenshots in `## Findings` so the reviewer can request them from the author.

## 5. Build a verification plan

Assign each check a stable ID: `C1`, `C2`, and so on. Record the exact command or external source, scope, revision, result, and relevant output.

Start with the latest required GitLab pipeline for the exact reviewed `head_sha`. Inventory its jobs and map their coverage to the changed components. Treat successful CI jobs as the primary evidence for checks they perform.

Verify all applicable categories through CI or focused local evidence:

1. Repository-prescribed verification from `AGENTS.md`, `CLAUDE.md`, contributor docs, or CI configuration.
2. Tests for changed behavior and bug regression paths.
3. Type checking, linting, formatting, build, and compilation for affected packages.
4. Migration, schema, codegen drift, or generated-file checks when applicable.
5. Security or permission checks when the change crosses an authorization or trust boundary.

### Do not duplicate CI locally

Do not run `just verify`, `just verify-all`, full test suites, whole-project type checks, lint, formatting, codegen, or builds locally when successful required CI jobs already ran those checks against the exact reviewed revision or its GitLab merge-result SHA for the same base and head.

Run a local check only when at least one condition holds:

- CI does not cover the changed behavior or affected component.
- A focused regression test or reproducer is needed to validate or attribute a potential finding.
- A CI job failed and a narrower local command will diagnose whether the MR introduced the failure.
- CI output is unavailable or too coarse to establish the relevant behavior.

Prefer the narrowest command that answers the open review question. Do not install unrelated frontend, optional analysis, or development dependencies merely to recreate a successful CI lane. Do not wait on a broad local command after exact-head CI has already supplied equivalent evidence; stop it and use the CI result.

For `butlerinc/butler`, use successful exact-revision pipeline jobs as evidence for the checks normally covered by `just verify` and `just verify-all`. Run only focused tests or checks for review questions not covered by those jobs.

For a bug fix, identify the regression test or deterministic reproducer that distinguishes the old and new behavior. Use CI results when CI executes that test. Run a focused base/head comparison locally only when attribution is unclear from the test, diff, and CI evidence. If no regression evidence exists, record the limitation and do not claim the bug is verified fixed.

### Attribute failures

For every failed CI or local check that may become a finding:

1. Determine whether the failure is attributable from CI logs, the diff, and existing tests.
2. If attribution remains unclear, run the narrowest equivalent check at `base_sha` and `head_sha` in isolated worktrees when feasible.
3. Classify the failure:
   - **Introduced:** base passes and head fails.
   - **Fixed:** base fails and head passes.
   - **Pre-existing:** base and head fail equivalently.
   - **Unknown:** the comparison cannot be run or is inconclusive.
4. Include the check ID and classification in the finding.

Do not convert a pre-existing failure into an MR finding unless the diff worsens it. Do not attribute a head-only failure to the MR without saying attribution is unknown.

If a required check lacks both CI coverage and a viable local execution path because of missing dependencies, credentials, infrastructure, or excessive scope, attempt a safe focused alternative. Record the gap and reason. Never imply it passed. Do not list an intentionally omitted local duplicate as a skipped check when exact-revision CI already covers it.

## 6. Decide the verdict

Use one verdict:

- **Approve:** no blocking findings; all required checks pass or any failures are conclusively pre-existing and unaffected.
- **Approve with nits:** approval conditions hold; only non-blocking findings remain.
- **Request changes:** the MR introduces a correctness, security, type-system, architectural, migration, or required-check failure.
- **Blocked:** required evidence is pending, unavailable, or inconclusive enough that approval would be unsafe.

Do not approve when the latest required pipeline is failing or pending, material risk lacks both CI and local evidence, the fetched revision does not match the MR head, or diff content is incomplete.

## 7. Write the final review

Return the full review in the response. If the user requests a file or the active environment requires user-facing artifacts in a designated directory, write a versioned report there. Do not hardcode an agent-specific path. Include the MR IID, short `head_sha`, and timestamp in the filename; never overwrite an earlier review.

Use this structure:

```markdown
# MR !<iid>: <title>

**Revision:** `<head_sha>` against `<base_sha>`
**Verdict:** Approve | Approve with nits | Request changes | Blocked
**Confidence:** High | Medium | Low

## Summary
<Intent, change outline, and overall assessment.>

## Findings

### F1 — <severity> — <new_path>:<line> — <title>
<What is wrong, its concrete consequence, and the smallest safe fix.>

- Introduced by MR: Yes | Unknown
- Blocking: Yes | No
- Evidence: C2, C5 | Static inspection | Screenshot review
- Test attribution: CI job `<job>` ran `<test>` | Local `<command>` failed at head and passed at base | Not test-derived

## Checks performed

| ID | Check or source | Execution | Scope | Result | Findings supported |
|---|---|---|---|---|---|
| C1 | GitLab job `<name>` at `<sha>` | CI | affected package | Pass | — |
| C2 | `<exact command>` | Local | regression path; head fail / base pass | Fail: introduced | F1 |
| C3 | GitLab pipeline `<id>` | CI | required pipeline | Pending | Verification blocker |

## Existing discussions
<Unresolved relevant threads and whether the MR addresses them.>

## Limitations
<CI coverage gaps, unavailable diff content or attachments, missing credentials, or attribution uncertainty. Do not list CI-covered local duplicates. Write `None` when empty.>
```

Order findings by severity, then by user impact. Omit empty severity subsections, but never omit the checks table or limitations. Use `F1`, `F2`, and stable IDs so each finding maps unambiguously to its evidence.

### Comment style

Keep comments simple and direct. State the consequence and the smallest safe correction. Use a severity label in the report heading, not in the comment prose. Quote only the minimum code needed when the location is insufficient. Mention a review principle only when it explains the correction.

Static findings must say `Test attribution: Not test-derived`; do not invent a test association. Findings from executable checks must identify the exact check and observed failure. A passing broad suite is supporting confidence, not proof that an unrelated static concern is absent.

## 8. Present the result

Lead with the verdict, finding counts, and top findings. State:

- exact reviewed `head_sha`
- GitLab pipeline state and the checks it covered
- focused local checks run, if any, and their outcomes
- which findings came from which checks
- CI coverage gaps or unavailable focused checks and their effect on confidence

Do not offer to post the review. Wait for the user to ask.

## Posting comments

Only after an explicit request to post comments, use `scripts/create_gitlab_draft_note.py`. First run it with `--dry-run` and inspect the JSON. Then create the note with `--confirm-create-draft`. If the user asked to post it, publish the created draft using GitLab's draft-note publish endpoint. If the user asked for a draft, leave it unpublished.

Supply distinct `--old-path` and `--new-path` for renames. For an added line, supply only `--new-line`; for a removed line, supply only `--old-line`; for unchanged context, supply both. Use the MR's current diff refs. If a note must change, delete and recreate the draft rather than risking a stale position.
