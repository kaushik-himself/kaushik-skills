---
name: evaluating-take-home-assignments
description: Use when evaluating a candidate's take-home coding assignment submission, reviewing interview code exercises, assessing software engineering applicant deliverables, reviewing contractor assignments or code submissions, or evaluating any code written as part of a hiring or contracting evaluation
---

# Evaluating Take-Home Assignments

Structured, repeatable process for evaluating candidate take-home submissions. Produces a consistent scorecard across multiple dimensions, backed by live execution evidence — not just code reading.

## Trigger Examples

- "review this take-home assignment"
- "evaluate this candidate's submission"
- "review the contractor assignment in this repo"
- "assess this code submission for [name]"
- "look at this interview exercise"
- "review this GitHub repo" (when context suggests it's a hiring/contracting evaluation)

## Evaluation Workflow

```dot
digraph evaluation {
    rankdir=TB;
    node [shape=box];

    explore [label="Phase 1: Explore\n(structure, deps, README)"];
    review [label="Phase 2: Code Review\n(read every file, assess quality)"];
    tests [label="Phase 3: Run Tests\n(execute suite, note coverage)"];
    live [label="Phase 4: Live Execution\n(run against real APIs)"];
    edge [label="Phase 5: Idempotency & Edge Cases\n(re-run, invalid inputs)"];
    report [label="Phase 6: Report\n(structured scorecard)"];

    explore -> review -> tests -> live -> edge -> report;
}
```

### Phase 1: Explore

Launch an Explore agent to map the full submission:
- Directory structure and all files
- Dependencies and language version
- README quality and setup instructions
- Data files or fixtures provided

**Read every source file.** Small submissions should be read in full — do not sample.

**Check for required test data and fixtures.** If the assignment spec references input files (PDFs, CSVs, sample data, etc.) that the code is expected to process, verify they are included in the submission. If they are missing, **ask the user to provide them before proceeding** — you cannot fully evaluate the submission without running it against the expected inputs.

### Phase 2: Code Review

Assess across these dimensions (details in Scoring Rubric below):
- Does the code meet all stated requirements?
- Architecture: separation of concerns, modularity, appropriate patterns
- Code quality: types, naming, logging, consistency
- Error handling: graceful degradation, retries, edge cases covered
- Testing: coverage of happy paths AND failure modes

### Phase 3: Run Tests

```bash
# Install dependencies and run the test suite
# Adapt commands to the project's tooling (npm, uv, pip, etc.)
<package-manager> install
<test-runner> --verbose
```

Record: total tests, pass/fail count, execution time, any skipped tests.

### Phase 4: Live Execution

**Do not skip this.** Run the application against real services if credentials are available.

**If credentials are missing from the repo** (expected — candidates should not commit secrets):
1. Check the assignment spec or README for references to API keys, tokens, or credentials
2. **Ask the user for the credentials before proceeding to Phase 6**
3. Do NOT produce a final report without live execution — flag it as incomplete

If the user cannot provide credentials, explicitly mark the Live Execution and Idempotency sections as **"NOT VERIFIED — no credentials available"** in the report rather than silently omitting them.

**When credentials are available:**
1. Start the service / run the script
2. Exercise the happy path with the provided test data
3. Verify outputs match expectations (correct API calls, correct data)
4. Check server logs for errors or warnings

### Phase 5: Idempotency & Edge Cases

1. **Re-run the same operation** — check for duplicate creation (matters, records, files)
2. **Invalid inputs** — wrong file types, missing fields, empty payloads
3. **Boundary conditions** — large files, special characters, concurrent requests

Document what the code handles and what it doesn't.

## Scoring Rubric

| Dimension | What to Assess | Weight |
|-----------|---------------|--------|
| **Requirements** | Does it do everything asked? All requirements met? | Critical |
| **Architecture** | Separation of concerns, appropriate patterns, modularity | High |
| **Code Quality** | Types, style, logging, naming, consistency | High |
| **Error Handling** | Graceful degradation, retries, timeouts, no silent failures | High |
| **Testing** | Coverage, failure modes tested, test quality, real data used | High |
| **Deployment & Docs** | README, setup instructions, config management, reproducibility | Medium |
| **Domain Implementation** | Quality of the core technical challenge (parsing, API usage, etc.) | High |

### Rating Scale

| Score | Rating | Description |
|-------|--------|-------------|
| 9-10 | Exceptional | Production-grade, significantly exceeds requirements |
| 7-8.5 | Strong Hire | Solid engineering, meets all requirements with quality |
| 5-6.5 | Borderline | Meets requirements but notable gaps in quality or coverage |
| Below 5 | Not Recommended | Missing requirements or fundamental engineering issues |

## Output Template

Structure the final evaluation report as follows:

```markdown
# Candidate Evaluation: [Name] — [Assignment Title]

## Context
[What was asked, requirements summary]

## Overall Rating: **[Rating Label]** ([Score]/10)
[1-2 sentence summary]

## Detailed Evaluation

### 1. Requirements Fulfillment ([Score]/10)
[How each requirement is met or not]

### 2. Architecture & Design ([Score]/10)
**Strengths:** [bullets]
**Observations:** [bullets]

### 3. Code Quality ([Score]/10)
[Same format]

### 4. Error Handling & Resilience ([Score]/10)
[Same format]

### 5. Testing ([Score]/10)
[Test count, pass rate, what's covered, what's missing]

### 6. Deployment & Documentation ([Score]/10)
[README, setup, config]

### 7. Domain-Specific Implementation ([Score]/10)
[Core technical challenge quality]

## Live Execution Results

### Tests: [X/Y passed] ([time])
### Live Run: [Results summary]
### Idempotency: [Pass/Fail — details]
### Edge Cases: [What was tested, results]

### Issues Found
[Numbered list of bugs, gaps, or concerns discovered during live testing]

## Follow-Up Interview Discussion Points
[5 questions to probe deeper in the interview]

## Summary Scorecard

| Category | Score | Notes |
|----------|-------|-------|
| Requirements | X/10 | ... |
| Architecture | X/10 | ... |
| Code Quality | X/10 | ... |
| Error Handling | X/10 | ... |
| Testing | X/10 | ... |
| Deployment & Docs | X/10 | ... |
| Domain Implementation | X/10 | ... |
| **Overall** | **X/10** | **[Rating]** |
```

## Common Mistakes

- **Code reading without running** — Always execute the submission. Bugs hide in runtime.
- **Penalizing over-engineering** — On a take-home, going beyond requirements shows initiative. Note it as a strength, not a concern.
- **Ignoring the README** — Setup experience matters. If you can't run it from the README alone, that's a signal.
- **Skipping idempotency checks** — When the task involves external APIs or data creation, always re-run to verify no duplicates.
- **Reviewing in isolation** — Consider the assignment's scope and time constraints. A take-home should be evaluated relative to what was asked, not against production system standards.
- **Forgetting follow-up questions** — The evaluation should generate concrete interview discussion points, not just a score.
- **Not asking for credentials** — Candidates correctly don't commit API keys. If the assignment requires an API key, ask the evaluator for it rather than skipping live execution silently.
- **Not asking for test data** — If the assignment references input files (invoices, CSVs, sample data) that aren't included in the submission, ask the evaluator to provide them. You cannot verify the code works without the data it's designed to process.
