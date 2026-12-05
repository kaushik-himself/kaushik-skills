# CRM sign-in in Anchor Browser

Use the configured Anchor Browser API client or CLI for the intended workspace.
Check the configured key before asking the runner to set up workspace access.
Use the repository client in `integrations/anchor_browser/client.py` for the workspace check.
For a selected identity, call `AnchorBrowserClient.get_identity` with the configured key through trusted runtime code.
A rejected key leaves workspace access unverified.
After enrollment, read the returned identity metadata with the inventory runtime's configured key.
A CLI enrollment result alone does not establish that the identity belongs to that workspace.
Use the same workspace for enrollment, identity metadata, and the enabled Eve grant.
This metadata check does not open a CRM session or test login.
Do not treat a missing identity as evidence that the configured key is invalid.
Bind the selected identity to the requested organization, login origin, and native or SSO login method.
Reuse a matching credential-backed identity when its configuration matches the request.
If several identities match, ask the runner to select one.
Configure supplied replacement credentials through the supported credential component, even when the login name stays the same.
Preserve the active connection while preparing replacement configuration.
If configuration needs a CRM login URL or sign-in method, ask the runner directly.
Ask whether the account uses MFA and which factor needs configuration. Ask for metadata, not a secret or current code.
Reuse matching recorded factor details instead of asking again.
The handoff identifies the connection but does not record its MFA status. Retain nonsecret factor configuration details separately.

## Enroll

For operator bootstrap, use the supported hosted credential-backed enrollment flow.
For the product's self-serve setup, preserve its direct credential enrollment and background worker contract.
Do not replace the product form with hosted enrollment or an operator Live View step.

- Open the CRM login URL through Anchor's hosted enrollment flow in the selected workspace.
- For a Dynamic Auth link, set `authMethod` to `dynauth` explicitly. Use the supported credential-backed flow for the CRM's sign-in method.
- Keep credential-backed enrollment responsible for storing the supplied login configuration.
- Use Live View only for required configuration interaction within the supported flow. Keep recording off.
- Keep Live View links private. The Anchor account dashboard is for workspace access setup only.
- Record the enrollment mode and any reported automation limits. Do not block configured setup solely because login remains untested.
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
A current authenticator code is not the reusable TOTP seed. Do not use a challenge test to validate the configuration.

For email, SMS, or another factor, verify the supported delivery mechanism and its authorization before using it.
Do not request a TOTP seed for those factors. Record manual interaction requirements and unsupported configuration honestly.

## Skip login verification

Complete credential setup from the supplied credentials, identity metadata, and grant configuration.
Do not test login, call `reauthenticate_identity`, run protected tenant probes, or exercise MFA challenges as completion checks.
This rule also applies to replacement credentials and requests for unattended configuration.
Do not require a candidate identity or fresh-login proof before returning the configured handoff.
Record `login not tested` and any reported automation limits. Do not claim successful login or unattended authentication.
For newly supplied credentials, keep `credentials_status` as `unverified`. That status does not block configured setup.
Preserve the product's ordinary enrollment, login, and background worker machinery. Do not add a separate verification step.

## Bind the Eve grant

Hosted enrollment does not add the identity to Eve's grant catalog.
Before building the handoff, require an enabled grant that binds the identity, provider, organization, and approved hosts.
Setup reads `dev/integration_factory/identities.json`, or the exact catalog selected with `--grant-secret-id`.
If the grant is missing, record a setup gap and request its authorized registration before inventory.
Passing `--anchor-identity-id` does not replace the grant or authorize new hosts.

## Return the configured handoff

Check the requested organization, provider, identity reference, login origin, and approved hosts against supplied configuration and grant metadata.
These checks do not require CRM login or a protected tenant read.
Return the configured handoff with `login not tested` once the identity and matching enabled grant references are available.
Select configured replacement credentials without a login-verification gate. Preserve existing connection details while preparing the replacement configuration.
Record the enrollment mode, factor type, identity reference, and auth option or task version when available.
Keep credentials, MFA material, and reusable session data inside Anchor.

[Anchor identity documentation](https://docs.anchorbrowser.io/essentials/authenticated-applications)
[Anchor factor mechanisms and preset flows](https://anchorbrowser.io/guides/embedded-browser-authentication)
