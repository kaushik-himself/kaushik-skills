# Start a fresh integration

Use this path after the runner selects **Start fresh**, or explicitly requests a fresh integration in the current request.
Ask for missing startup details directly. Do not search Slack, Linear, project sources, or other chats unless the runner requests that search.
In `routing_check`, inspect supplied metadata and describe the route without authentication, protected reads, or inventory dispatch.
Execute the procedure below only in `execute` mode.
Continue from metadata collection to trusted auth, then the selected stages. Leave implementation, verification, and repairs with the existing coordinator.

## Collect nonsecret details

Collect the CRM provider and login URL, Eve organization UUID and name, and auth method.
Use `--provider` for CRM names or configured identifiers. Known names resolve without case sensitivity.
Use `--provider-identifier` for an exact key, including keys that match a CRM display name. Existing handoff keys remain unchanged.
Choose `anchor`, `application`, or `stored_login` for the existing trusted auth component.
Reuse supplied values. The CLI can collect missing nonsecret fields from the runner in an interactive terminal.
When the runner cannot use that terminal, ask for the missing fields together and pass the answers as flags.
Do not collect passwords, API keys, MFA material, or reusable sessions in chat or startup arguments.

For a new local organization with `stored_login`, run ordinary interactive setup without `--organization-id`.
For `anchor` or `application`, use an authorized organization provisioning path that does not collect CRM credentials.
Do not switch authentication methods or collect a password or TOTP seed merely to create the organization.
If no such provisioning path is available, retain a local-organization prerequisite blocker and continue independent authorized work.
Retain the provisioned organization UUID and name. Never substitute an unprovisioned UUID.
Build the selected auth handoff through its existing setup path. Anchor still requires the enrolled identity and enabled Eve grant.

Run from `src/document_extractor` with the Butler Python environment.
First confirm that `uv run python -m scripts.integration_factory_startup --help` succeeds.
If the module is missing, integrate the startup CLI dependency only when the request authorizes code changes.
Otherwise, retain the setup blocker and continue independent authorized work. Do not substitute an unreviewed script.

Collect startup metadata:

```bash
uv run python -m scripts.integration_factory_startup --output "$RUN_DIR/startup.json"
```

Pass known nonsecret values to avoid repeated prompts:

```bash
uv run python -m scripts.integration_factory_startup \
  --provider "$CRM_PROVIDER" --crm-url "$CRM_URL" \
  --organization-id "$ORG_ID" --organization-name "$ORG_NAME" \
  --auth-method anchor --unattended \
  --output "$RUN_DIR/startup.json"
```

Replace `anchor` with the selected `application` or `stored_login` method.
Use `--unattended` only when the command flags supply all required details. Otherwise, let the CLI collect the missing metadata.
For an existing `SetupHandoff`, also pass `--setup-handoff "$SETUP_HANDOFF"`.
The CLI retains its reference and hash after checking the provider, organization UUID, and selected auth method against it.
Use a new absolute private output path outside Git. Retain earlier startup artifacts when restarting or resuming.

The CLI writes metadata and sets `next_stage` to `setup` and `resume_stage` to `crm_inventory`.
It does not authenticate, prove tenant access, start inventory, or complete the workflow's setup step.

## Complete configured connection setup

Read the startup artifact and continue with the selected auth method without another project-context search.
Before trusted setup or enrollment, bind that artifact to a private workflow checkpoint and save a running setup attempt.
Retain the dispatch key, attempt count, selected targets, and remaining budget before the trusted component starts.
Save its execution or identity reference as soon as it returns. Reconcile an uncertain enrollment outcome before retrying.
On resume, reuse the retained attempt and connection result. A missing handoff alone does not justify another enrollment.

- **Anchor:** follow [hosted CRM sign-in](anchor-authentication.md) in the configured workspace. Reuse the selected matching identity or enroll it there.
- **Application:** reuse selected Eve connection metadata. Use its ordinary configuration flow only when the required connection is missing.
- **Stored login:** use the existing `integration_setup` credential selection and hidden terminal prompts. Keep credential values inside that trusted component.
  For the first login on a provisioned local target, pass `--credential-source new --organization-id "$ORG_ID"` and the selected provider.
  This requires setup support for local organization selection without a credential catalog entry.
  If that helper capability is absent, retain a setup dependency blocker. Do not select another organization or duplicate its credentials.

The existing new stored-login prompts support Microsoft SSO with password and TOTP. Use the appropriate hosted or application flow for other login methods.

Pass the selected provider, organization, and credential or enrolled identity to the existing setup CLI.
Emit or reuse `SetupHandoff` through [the ordinary setup path](../SKILL.md#bind-the-inputs).
For application connections, retain the explicit auth provider, auth type, and trusted application tunnel as the existing setup contract requires.
An existing handoff avoids repeating credential collection. Complete setup from configured credentials and selected connection, identity, grant, and reference metadata.
Record **login: not tested**. Do not run fresh-login, reauthentication, MFA-challenge, or protected tenant-read probes to complete setup.
Unverified login alone does not block setup, enrollment-reference recording, or handoff completion.
Retain startup metadata, the handoff, and configured references as the setup step's bound inputs and result.
Never copy credential values into `startup.json`, the handoff, workflow state, logs, or reports.

## Continue into inventory

After setup-only work, retain its receipt and return to final checks within the selected scope. Do not dispatch inventory.
For selected inventory work, use its configured connection and grant prerequisites.
Perform its ordinary reads and tenant/scope checks within that data stage, without a separate login-proof step.
Reuse matching retained authorized inventory when it satisfies the selected scope.
Fresh browser inventory requires a matching browser identity and its enabled Eve grant.
An application-login handoff provides metadata. It does not provide browser access or an Anchor grant.
When those browser prerequisites remain absent, retain an inventory blocker and continue independent authorized work.
Once the required browser access exists, invoke `crm-api-inventory` with the handoff and selected connection.
Start with API catalog and population metadata.
When the selected scope includes raw case-data verification, reserve untouched verification cases before inspecting business payloads.
Pass protected IDs and complete inspection history through the existing [sampling procedure](case-data-verification.md#reserve-before-case-exploration).
Discovery-only inventory does not require the raw verification holdout or its metadata feature rules.
Retain all inspected cases in history so later verification can exclude them.
Then continue detailed inventory and the existing workflow. Do not add another connector executor or sampling algorithm.
