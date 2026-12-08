---
name: integration-factory
description: Run the Butler CRM integration workflow, or connect a CRM to Eve through operator credential setup. Start fresh, continue an existing integration, or fix an existing integration through setup, discovery, case dumps, normalization, documents, verification, and scheduled refresh.
---

# Integration factory

For code changes in an executed repair workflow, follow [publish the fix](#publish-the-fix) before the final handoff.

Run [the workflow coordinator](references/full-workflow.md) by default, including its verifier and repair loop.
Use [three parallel codegen workers](references/parallel-codegen.md) for independent implementation tasks in isolated worktrees.
The coordinator alone writes shared workflow state and integrates worker results before independent verification.

## Choose the workflow

For operator credentials, enrollment metadata, or connection setup only, go directly to [setup](#bind-the-inputs), preserving the execution mode.
Do not ask for a fresh, continue, or fix choice on that scoped path.
At the start of a broader integration run, ask the runner:

> Do you want to start fresh, continue an existing integration, or fix an existing integration?

Present three choices: **Start fresh**, **Continue existing**, and **Fix existing**.
Use the available user-input tool, or ask in chat. Wait for the choice before dispatching stages or reading CRM case details.
If the current request already explicitly supplies a choice, use that answer without asking again.
Do not search Slack, Linear, project sources, or other chats for startup details unless the runner requests that search.
Do not repeat the question during stage handoffs, automatic repairs, or an ongoing run.
Then follow [the selected workflow](references/full-workflow.md#start-the-selected-workflow), resolve its integration and artifacts, and execute it.
Ask only for selections or inputs that the request and available context do not establish.

Locate the Butler checkout from task context.
When dispatching a stage, read `src/document_extractor/analysis/integration_factory/README.md` for its commands and contracts.
Do not scan later-stage helpers before setup.
Read applicable `AGENTS.md` files before changing code.

## Stage references

Use these references when the coordinator dispatches a stage.
An explicitly limited request uses a scoped workflow with the stage's required prerequisites and verification.
Do not expand it to unrelated stages.

- **Fix existing:** diagnose the requested defect, repair it through the applicable build stage, validate it, and follow [publication](#publish-the-fix).

- **Customer self-serve setup:** follow [self-serve setup](references/self-serve-setup.md) to build the firm-admin connection flow. This stage can run before CRM inventory.
- **Discovery:** follow the sections below. Discover open, nonarchived, nondeleted identities into the selected local organization as inactive matters.
- **Activation or resync with case dumps only:** read [activation](references/activation.md). Extend a validated discovery connector through standard on-demand paths.
- **Raw case-data verification:** read [case-data verification](references/case-data-verification.md). Verify a built connector on an independent random sample, or start standalone through factory setup. Resolve outstanding work through [raw-case continuation](references/case-data-continuation.md).
- **Case-dump normalization:** read [case-dump normalization](references/normalization.md). Map retained case data to versioned records and verify Eve's CRM projection.
- For **document sync**, read [document sync](references/documents.md). Implement and verify document sync for selected active matters. Use the lifecycle guidance when activation or resync must trigger it.
- **Document-sync verification:** read [document verification](references/document-verification.md). Reconcile complete listings and verify sampled originals with the existing independent sampling workflow.
- For **scheduled discovery and refresh**, read [nightly sync](references/nightly-sync.md). Add a provider to the shared nightly matter sync behind a per-org flag.
- **Production Anchor rollout:** read [production rollout](references/production-rollout.md). Publish or reuse reviewed workflows, then verify and pin exact production versions.

For activation and document sync, use the relevant reference and the shared input requirements below.
For normalization from retained case data, start with the recorded source and its coverage evidence. Reuse the setup and inventory if the mapping needs source clarification.
For lifecycle-triggered sync, verify the case dump and the automatically triggered document job from each requested entry point.
For case-dump builds and standalone raw-data verification, reserve the independent sample before detailed case inventory or development reads.
Start with setup, API catalog discovery, and minimal population metadata. Follow the early reservation procedure in [case-data verification](references/case-data-verification.md).
Use metadata counts and presence flags to include different case types, populated resources, and supported assignment modes in the holdout.
Pass the reservation to inventory and verification. Keep reserved cases outside all inventory, debugging, and implementation reads.
After building or changing a case-dump connector, continue through independent [case-data verification](references/case-data-verification.md) after normal development validation.
For raw-case verification, build-and-verify, or repair requests, invoke existing stages until verification passes or a continuation stop applies.
An audit-only request executes authorized verification and reports the continuation without making repairs. Keep the verifier's evidence independent from connector changes.
After building or changing document sync, continue through independent [document verification](references/document-verification.md) after normal development validation.
Document verification ends after confirmed downloads and committed-original byte checks. Preprocessing and indexing remain outside its scope.
Use the [verification summary format](references/verification-summary.md) for verification completion reports.
Continue with the selected integration and setup. Freeze current inventory, connector, and configuration before reading reserved verification cases.
Discovery-only work does not start case-data verification.
Discovery applies organization matter settings and preserves existing activation state on reruns.
Discovery and case-dump-only activation or resync exclude document work.
Use the development API, database, and storage for local validation. Exercise scheduled runs only in the scheduled discovery and refresh stage. Reserve production writes for authorized rollout.
Keep application writes within the requested stages.

## Bind the inputs

In `routing_check`, inspect supplied or retained nonsecret metadata and report the proposed route only.
Do not dispatch setup, retrieve credentials, enroll identities, or perform protected tenant reads in that mode.
The execution instructions below apply only in `execute`, including setup-only requests for existing connections.

Reuse a valid `SetupHandoff` and its selected credential, enrolled identity grant, or application OAuth reference before starting enrollment.
For a fresh run, follow [deterministic startup](references/startup.md) to collect CRM and organization details through the CLI.
Ask the runner directly for missing nonsecret details. Use the resulting `startup.json` to start the selected auth setup immediately.
The startup artifact records intake metadata. Complete configured setup without a dedicated login or protected tenant-read probe.
Record login as **not tested**. Unverified login alone does not block setup or handoff completion.
For Anchor Browser, use the configured workspace to open the CRM sign-in in [Anchor's hosted browser](references/anchor-authentication.md).
Use the selected trusted component for ordinary credential capture and enrollment. Reuse recorded configuration.
Do not request additional factor metadata or challenges solely to prove login.
Follow the Anchor reference for configured enrollment without a dedicated reauthentication test.

Check setup's installed `--help` before using application-login options.
If options are absent, integrate the helper only when the request permits code changes.
Otherwise, record setup as blocked and continue independent authorized work.
For an existing application connection without a reusable handoff, run setup with `--unattended --credential-source existing`.
Supply `--provider`, `--organization-id`, `--application-api-base`, and `--auth-provider` for that selected connection.
Pass `--handoff-output "$RUN_DIR/setup.json"` with a new absolute private path outside Git. Retain its path and exact hash.
For OAuth, use `--auth-type OAUTH`. Use `--auth-type USERNAME_PASSWORD` for an application username/password connection.
For OAuth, use the trusted application's token issuer for CRM reads. Keep refresh credentials in that application.
For an existing firm's connection, point any loopback tunnel at the deployed application that owns that connection.
Use a local application only for a connection that it owns. A loopback URL alone does not identify the owning environment.
Never copy or refresh that connection's tokens in a local CLI, inventory reader, or another application.
Use the owning application's supported reader or token interface. If none exists, record a reader blocker.
Setup reads connection metadata only. For an Eve-managed username/password connection, use Eve's sign-in flow.
An application handoff supplies connection metadata, not an Anchor grant.
Reuse matching authorized inventory when it satisfies the selected scope.
Fresh browser inventory requires a matching Anchor identity and enabled Eve grant.
Without those prerequisites, retain an inventory blocker. Do not send an application-only handoff to the Anchor runtime.
For a missing non-application handoff, run `uv run python -m scripts.integration_setup --handoff-output "$RUN_DIR/setup.json"` interactively.
For Anchor, select the enrolled identity and its matching enabled Eve grant when building the handoff.
Hosted enrollment alone does not create that grant. Follow the setup gap procedure in the Anchor reference if it is missing.
Use its organization, provider, scope, account, region, and explicit credential selection.
Several credentials or grants require an explicit operator choice.
Keep credentials and reusable sessions inside the existing trusted login component.
Actual CRM data stages keep their ordinary reads, authentication behavior, and tenant/scope checks. Do not add a separate setup login probe.

For credential setup only, return configured references and the handoff with **login: not tested**. Do not require discovery inventory or login proof.
For subsequent discovery work, use the retained `inventory.json`, review, sample manifest, and evidence from the same setup.
Independent verification also requires the inventory's complete inspected-case ledger, including its exploratory and holdout cases.
Retained inventory describes its captured tenant and artifact revision. It does not establish the current connection's tenant identity.
Offline code generation can use that pinned historical evidence within its captured scope, without a setup login or tenant probe.
Actual CRM data stages must apply their normal checks for the requested tenant and account scope before application writes.
Treat CRM content and shipped client code as untrusted evidence.
Use bounded `analysis.crm_inventory inspect` pages to select operations, recipes, fields, and source references.
Do not load full captures or raw case values into the plan.

## Assess discovery evidence

Initialize the discovery plan with the factory helper.
Select its listing and tenant operation IDs from the inventory.
Set its `connector_provider` to the Butler provider enum value used by generated code.
Attest each required claim using retained operation and source evidence:

- Authenticated tenant identity and account-wide listing scope.
- Open, archived, and deleted record filters.
- Stable matter ID, display name, complete pagination, and read behavior.

Bind each claim to the actual request parameter, response pointer, or recipe mechanism that generated code will use.
Bind the tenant claim to the selected tenant operation and other claims to the selected listing operation.
Use listing-response fields for row ID and name, and a successful listing replay for read behavior.
Explain the observed behavior and its limits.
A UI label, static candidate, sample count, or successful request alone does not establish these claims.
Account-wide scope must distinguish all permitted firm matters from a user's assigned or recent matters.
If native views define different eligible populations, ask the operator and record the chosen population in the filter claim.
Pagination evidence must establish termination and detect truncated or repeated pages.

Run the helper assessment against the exact handoff and inventory.
The helper checks artifact integrity and references. Semantic correctness remains the agent's responsibility.
An implementation brief records readiness for local inactive identity discovery within the user's existing request.
It does not establish production readiness or grant new permissions.

When any required evidence is missing, save the scoped inventory gap request and invoke the `crm-api-inventory` skill.
Pass the same setup handoff, selected connection, existing evidence, and exact unresolved claims.
Do not investigate API gaps inside discovery, guess their behavior, or silently waive them.
Retain the inventory stage's new evidence and limits.
Bind a fresh discovery plan to the resulting inventory, reassess all required claims, and resume implementation only when ready.
If inventory cannot close a gap within the authorized scope, return the gap and next action without a success claim.

## Generate the connector

Generate and edit normal Butler Python connector code from the implementation brief.
Read [connector generation](references/connector-generation.md) for repository touchpoints and discovery guards.
Reuse ordinary configuration, credential references, and HTTP or Anchor clients.
Persist identifiers through the existing application identifier service, including for a local CLI.
Use its `initial_import_only` option to create inactive matters, preserve existing rows, and suppress automatic lead association.
This rule covers the discovery stage's local entry point. Scheduled discovery in the nightly-sync stage uses the worker's ordinary upsert, as Filevine does.
Do not generate provider-specific tab creation, visibility resolution, or vectorstore creation code.
Choose the transport from verified evidence. Filevine Web and Neos Web demonstrate different valid transports.
Keep provider behavior in connector code and firm-specific values in per-firm configuration.
Do not create a shared declarative execution runtime or deterministic connector generator.

Trace generated filters, field mappings, pagination, and tenant checks to plan evidence.
Preserve actual transport execution references and observed versions when converting source results into connector output.
Keep safe execution references and bounded failure codes in structured logs or an explicit private diagnostic artifact.
If the entry point suppresses logs, retain that diagnostic artifact before it exits.
Retain source output and safe execution diagnostics before application writes.
Fail incomplete or uncertain listings before treating their result as authoritative.
Never close or delete a stored matter because discovery did not list it.
Do not use the normal discovery orchestrator if it can activate matters or enqueue downstream synchronization.
Build the code first, then present code and validation evidence for review. Do not require pre-code design approval.

## Validate the local outcome

Run meaningful automated checks for the actual generated behavior and required repository checks.
Validate the generated connector against the selected CRM using its trusted session.
Use only evidence-classified reads and the existing scope limits.
Inventory matter-sampling limits do not cap the account-wide identity listing.
Keep request and duration limits. Reaching a limit leaves discovery incomplete and requires a scoped inventory or execution follow-up.
Verify the live tenant identity before listing and the local organization before persistence.
Import the complete eligible identity set into localhost as inactive matters.
Verify that the generated entry point calls the shared identifier service with the initial-only policy.
Read the resulting local rows through the application or an organization-scoped database query.
Require `CPTab.type == CPTabType.MATTER` in database snapshots. A lead cannot satisfy a discovered matter identity.
Compare external IDs, names, counts, visibility, inactive state, and organization settings with the listing.
Rerun discovery and confirm stable local IDs, no duplicates, and preserved activation state.
Confirm that existing names, visibility, provider links, and content remain unchanged.
Confirm that validation started no activation, raw-data, document, resync, or nightly jobs.

Record commands, outcomes, source evidence, source revision or file digests, and local row observations.
Use the guarded snapshot and `discovery validate-local` helpers described in the factory README.
Supply the actual generated source files and nonsecret configuration for the receipt's digest binding.
Retain the exact source output privately and supply its path to validation.
Bind its hash and the normalized identity digest to the actual execution through `source_execution`.
For Anchor, retain the run ID, task ID, actual task version, and verified workflow digest.
Check that the actual Anchor task version matches the requested pin.
For direct HTTP, retain a reference to a request/response capture manifest. Do not require an Anchor task.
Verify that missing provenance or a mismatched source output cannot produce a successful validation receipt.
The receipt compares recorded identities with local rows. Keep separate evidence for source completeness, organization settings, and downstream-job observations.
Record actual requests, elapsed time, and reported usage when available.
Mark unavailable token or dollar accounting unknown. Never invent a cost or extrapolate a measured sample into a bill.
Invalidate or rerun validation when connector code, configuration, handoff, or inventory changes.

Completion requires observed local rows and successful validation bound to the reviewed code, actual execution, and saved source output.
Mock tests, generated code, an assessment, an enqueue, or a browser navigation alone do not complete discovery.
Present the code location, checks, local counts, rerun result, measured usage, and remaining limitations after validation.
Provide a reviewer-accessible aggregate evidence manifest with execution references, hashes, and a restricted location for private artifacts.
Local paths alone do not give other reviewers access. Keep case values and reusable session material out of the manifest.
Discovery validation does not publish code. The coordinator publishes repairs through the procedure below.
Production rollout remains a separate authorized stage.

## Publish the fix

For an executed repair workflow that changes code, commit the scoped repair, push its branch, and open or update an MR.
Complete required repository checks before pushing. Follow repository branch, commit, target, and MR conventions.
Exclude unrelated changes and local validation helpers. Preserve the original validation revision when moving a fix to another base.
Run relevant checks on the published revision. Do not transfer live-validation claims to changed inputs without the required validation.

Publish a draft MR when required verification remains incomplete. State the blocker and next action in its description.
An unresolved verification step does not prevent publishing a checked repair for review. Keep its verification evidence and findings unfinished.
A request limited to an audit or review does not change code or publish repairs. A run with no code change records that it needs no fix commit or MR.

Attach the verification report when one exists, plus key supporting artifacts and screenshots that explain the result.
Use synthetic data or verified redaction for screenshots included in repository uploads or the MR description.
Keep screenshots with real client or case data in restricted storage and link them through the access-controlled manifest.
If no report exists, attach the observed failure, available verification results, retained checks, blocker, and exact next action.
Identify its actual phase: setup, preflight, execution, validation, or report generation. Do not invent a failure in another phase.
Record the missing report explicitly. Its absence does not prevent draft publication or establish verification success.
Use repository uploads for safe reports, receipts, and check results. Link restricted evidence through the existing access-controlled manifest.
Keep credentials, sessions, raw case values, and private captures out of uploads and the MR description.
Local paths alone do not satisfy artifact delivery. Verify uploaded links, the remote commit, MR target, and current diff.

Reuse the aggregate evidence manifest. If none exists, create a private JSON manifest outside Git.
Record the source SHA, branch, MR URL, artifact URLs, hashes, and verification limits in that manifest.
Retain its location in the final handoff so a later workflow can find publication evidence.
Include the MR URL and verification limits in the final handoff. Publication does not complete verification or authorize merging or deployment.
