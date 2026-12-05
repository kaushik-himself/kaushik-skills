# CRM sign-in in Anchor Browser

Use the configured Anchor Browser API client or CLI for the intended workspace.
Check the configured key before asking the runner to set up workspace access.
Use the repository client in `integrations/anchor_browser/client.py` for the workspace check.
For a selected identity, call `AnchorBrowserClient.get_identity` with the configured key through trusted runtime code.
A rejected key leaves workspace access unverified.
Without an existing identity, use the supported enrollment result to verify workspace access.
Do not treat a missing identity as evidence that the configured key is invalid.
Bind the selected identity to the requested organization, login origin, and native or SSO login method.
Reuse a matching credential-backed identity. If several identities match, ask the runner to select one.
If enrollment needs a CRM login URL or sign-in method, ask the runner directly.
For new or replacement enrollment, ask whether the account uses MFA and which factor it uses.
Ask for factor metadata, not a secret or current code.
Reuse a valid handoff and matching recorded factor details for later stages.
The handoff identifies the connection but does not record its MFA status. Check retained setup evidence for that metadata.
Ask for missing MFA status and factor details when authentication recovery or requested unattended proof needs them.

## Enroll

For operator bootstrap, use the supported hosted credential-backed enrollment flow.
For the product's self-serve setup, preserve its direct credential enrollment and background worker contract.
Do not replace the product form with hosted enrollment or an operator Live View step.

- Open the CRM login URL through Anchor's hosted enrollment flow in the selected workspace.
- For a Dynamic Auth link, set `authMethod` to `dynauth` explicitly. Use the supported credential-backed flow for the CRM's sign-in method.
- Keep credential-backed enrollment responsible for automatic sign-in. Use Live View only for required interaction within that supported flow.
  Keep recording off. Completing a browser login alone does not establish automatic credential enrollment.
- Keep Live View links private. The Anchor account dashboard is for workspace access setup only.
- Record a setup gap if enrollment uses a manual-only profile or Anchor reports `automatable: false`.
- Preserve the active connection and its saved profile while configuring a replacement.

## Enroll the MFA factor

Use the factor supported by the account and the selected Anchor application auth flow.
TOTP, email codes, SMS, push approval, and passkeys need different enrollment and recovery paths.
For TOTP, use the selected application's supported credential-backed enrollment mechanism.
The native Filevine self-serve path supplies `totp_secret` without a preset. Preserve that path.
If the application requires a preset flow, verify its `username_password` and `authenticator` methods. Pass its ID as `authOptionId`.
The repository's `AnchorBrowserClient.create_identity` accepts `totp_secret` with an optional `auth_option_id`.
Have the existing trusted credential component supply the seed through its protected secret input or approved secret store, directly to Anchor.
Do not put the seed in tool arguments, command-line flags, shell history, chat, logs, screenshots, artifacts, or Eve grant metadata.
Anchor's public CLI advertises `--authenticator-secret`. That does not make a seed-bearing command safe for this workflow.
A hosted TOTP-secret field is not established by these instructions. Verify the available input before directing the runner to it.
If no trusted input and transfer component is available, retain a setup gap instead of collecting the seed yourself.
A current authenticator code is not the reusable TOTP seed and cannot establish unattended reauthentication.

For email, SMS, or another factor, verify the supported delivery mechanism and its authorization before using it.
Do not request a TOTP seed for those factors. Mark manual approvals and unsupported factors as requiring human reauthentication.

## Prove automatic reauthentication

Use the candidate identity's supported fresh-authentication path before declaring unattended setup complete.
The repository exposes `AnchorBrowserClient.reauthenticate_identity`. Retain only its nonsecret result and the expected tenant observation.
An authenticated result or a new browser session alone does not prove a fresh login or an MFA challenge occurred.
Confirm that Anchor performed a fresh login and reached the expected tenant without human authentication input.
When the account uses MFA, also confirm that Anchor completed the configured factor without human input.
When the operator confirms that the account does not use MFA, record the MFA outcome as not applicable. Fresh automatic login and tenant access can establish unattended password login.
An unknown MFA state or an unobserved enabled factor leaves MFA proof incomplete.
A reused valid profile or a `profile`-only method does not prove a fresh login.
Setting `identity_skip_validation=false` validates the profile. It can still reuse a valid session without exercising MFA.
Use an isolated candidate or an authorized test account to exercise reauthentication. Preserve the active connection during this test.
Record factor type, flow reference, identity reference, fresh-login outcome, MFA outcome, and protected tenant-read result without factor values.
If the account uses MFA or its MFA state remains unknown, and the test cannot exercise it, retain unattended MFA reauthentication as unverified.
Reuse recorded proof with a valid handoff. Repeat enrollment or reauthentication proof when authentication recovery or changed configuration requires it.

## Bind the Eve grant

Hosted enrollment does not add the identity to Eve's grant catalog.
Before building the handoff, require an enabled grant that binds the identity, provider, organization, and approved hosts.
Setup reads `dev/integration_factory/identities.json`, or the exact catalog selected with `--grant-secret-id`.
If the grant is missing, record a setup gap and request its authorized registration before inventory.
Passing `--anchor-identity-id` does not replace the grant or authorize new hosts.

## Confirm the tenant

Complete setup after credential-backed enrollment and a successful protected read for the expected CRM tenant.
Anchor can reuse a valid saved profile for this read. Continue the requested inventory or discovery after the tenant matches.
On reconnect, keep the current link until the candidate reaches the expected tenant.
If Anchor returns HTTP 412 immediately after enrollment, retry once on the same identity and record both results.
Record the enrollment mode, identity reference, auth option or task version when available, and the tenant result.
Keep credentials, MFA material, and reusable session data inside Anchor.

[Anchor identity documentation](https://docs.anchorbrowser.io/essentials/authenticated-applications)
[Anchor factor mechanisms and preset flows](https://anchorbrowser.io/guides/embedded-browser-authentication)
