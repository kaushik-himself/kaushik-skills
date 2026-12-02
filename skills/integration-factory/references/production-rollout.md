# Production Anchor rollout

Use this stage when the request authorizes publication or pinning for a production deployment.
Carry forward verification evidence from the connector stages. Keep tenant enablement, schedules, and backfill outside the workflow release.

## Select the source and deployment

- Fetch the latest merge requests, their dependency chain, and the intended deployment branch. Record exact source and merge SHAs and the CI result that covers the selected tree.
- Select a reviewed revision that includes the required runtime and workflow changes. Compare the built workflows when an open dependency overlaps the same files. Use the merged revision if it already provides the required behavior.
- Use a clean worktree. Build each workflow with the provider's packager and hash the complete specification with `integrations.anchor_browser.mutation.workflow_digest`. Include embedded JavaScript, shared helpers, and input and output schemas in the comparison.
- Identify the deployment and its configured Anchor account. For Butler `app`, follow [the Filevine production process](../../../../../../docs/anchor-workflow-pins.md) and use the production AWS profile and the deployment-scoped Anchor secret. Exclude ambient Anchor key overrides. Verify access to an existing `app` task in the intended Anchor project before publishing. Production and development keys can expose the same project.

## Publish and verify in Anchor

- Inspect the release inventory and published versions for each workflow. Reuse an exact match visible through the production credential when its execution settings pass. A task name, draft, or latest alias alone cannot establish a match.
- Use the provider's supported publisher. For Filevine, use `scripts.anchor_browser.deploy_task --deployment app` and follow its pin and acceptance guidance. For other providers, use their builders and the shared `AnchorBrowserClient` for deployment and verification. A development-only publisher's dry run can build the payload.
- For bounded deterministic reads, configure the candidate to disable AI fallback and set automatic retries to zero. Avoid changing settings on an active task. Use a separate candidate task when publishing or changing settings could affect existing callers.
- Publish only missing matches. Capture the returned task ID and positive integer version. If a write times out, inspect the task and version inventory before retrying.
- Call `AnchorBrowserClient.validate_read_task` for deterministic reads. It reads task settings and the exact `/v1/task/{task_id}/{version}` version, checks the version and workflow language, decodes the code, and compares its digest with the packaged source. Apply the provider's additional release checks for other workflow types, including mutation acceptance where required.
- Record the deployment, Anchor project, source SHA, task kind, task ID, version, workflow SHA-256, settings and result. Retain the previous verified production pin, or record that this is the first pin.

## Smoke test and pin

- Use a verified tenant, enrolled identity, and matter within the authorized read scope. Use the provider's trusted session flow. Set explicit request, page, and duration limits and start each exact version once. Keep the release limited to the named workflows.
- Check the observed run version and the provider result or expected refusal. A paginated discovery run deliberately capped at one page can verify authenticated progress and limit handling. Full discovery requires complete coverage. For documents, use listing-only mode when listing establishes the requested coverage. Record run IDs, measured calls, outcomes, and limits. Keep tenant data and credentials out of the release record.
- Add each verified task ID and version to the provider's production registry and each digest to its publication record. Preserve development pins. Use the provider's pin checker or compare the built workflows, registry, and publication record directly. Resolve every pin through the application entry point in a fresh process configured for the target deployment.
- Submit the pin changes through Butler's normal review and release path. After deployment, confirm the running API and worker artifacts contain the release revision. Verify that the deployed application resolves each pin without starting a write, queueing work, or enabling a schedule. Report Anchor readback, workflow smoke, candidate application resolution, and live application resolution separately.

## Roll back

Re-read the previous verified task version and its settings in the production project.
Restore the previous pin and publication record together. Restore the matching packaged source or release when its digest or runtime contract differs.
For a first publication, revert the pin, record, and corresponding check requirements.
Use the normal application release path. Verify the deployed resolver and repeat any applicable bounded read.
Keep Anchor versions available for rollback.

If access or a dependency blocks a stage, record what you need and which checks passed.
