# Human review report

Write `review.md` to help a reviewer choose the next action.
The compiler's `report.md` remains an evidence index. Successful compilation does not establish implementation readiness.

## Opening order

1. State the inventory status, target organization, account scope, and intended implementation scope.
2. Recommend investigating material gaps, proceeding with documented limits, or proceeding without material caveats.
3. Rank the actual or potential gaps. Explain the evidence, impact, next check, and closure or deferral criterion.
4. Give the reviewer concrete next steps in priority order.
5. Summarize the discovered APIs and object families. Link the complete operation index and field ledger.

Put sampling details, methodology, source hashes, and full field tables after this decision summary.
Preserve observed, inferred, inaccessible, and unexplored states. Label uncertainty instead of inventing a missing-data finding.
Keep field counts separate from distinct business fields and implementation readiness.
State whether source payloads are original or an earlier masking run rewrote them. Re-capture rewritten evidence before validating affected business values.
List size-limit, MIME, and unavailable-body gaps explicitly. Retained samples do not establish full-organization ingestion.
Report failed attempts separately from operations with observed responses. Link retained failure audits and explain their coverage impact.
Distinguish reads, writes, and unknown semantics. Explain conflicting classifications through their individual evidence. Do not infer semantics from HTTP methods.
List confirmed application-initiated writes observed during navigation, with source references, affected scope, and known consequences.
Distinguish these from deliberate agent actions. Leave uncertain semantics unknown, including POST requests without mutation evidence.
Link private source evidence without copying known session tokens or cookies into the report. Preserve business data in the original captures.

## Recommendation criteria

Assess gaps against what the proposed integration promises to collect or map.
An unverified association can prevent correct record attachment. Missing retrieval evidence can prevent a promised data-coverage claim.
Such gaps need targeted follow-up before recommending the affected implementation scope.

A gap can be minor when evidence shows limited impact on the agreed scope.
Explain what the implementation can omit, preserve raw, or handle as partial without losing promised data or correctness.
Recommend proceeding with those documented limits when no material uncertainty remains for that scope.
Do not call a gap minor merely because the agent did not investigate it or found few examples.

Separate out-of-scope validation from current readiness. It must not automatically block a narrower implementation.
Avoid a fixed CRM checklist. Derive the important gaps from this CRM's evidence and the intended behavior.
If a gap could close through scope confirmation, name that option alongside additional exploration.

## Curated decision

Keep the decision consistent with `review_assessment` in `knowledge.json`.
Suggested keys are `status`, `decision_scope`, `recommendation`, `rationale`, `gaps`, `deferrals`, and `next_steps`.
Each gap should identify its evidence and implementation impact. It should distinguish a known omission from unverified coverage.
Resolve evidence paths relative to `knowledge.json`, or declare their base explicitly.
