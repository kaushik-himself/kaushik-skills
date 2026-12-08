# Self-serve CRM setup

Let a firm admin connect or reconnect a CRM in Eve Settings → Integrations. Keep the operator
setup handoff for inventory work. This stage configures the product's connection.
Complete factory setup from the selected organization, configured credentials, connection, identity,
grant, and reference metadata. Report login as **not tested** and credentials as **UNVERIFIED**.
Do not add a login, MFA, or native-tenant proof task to complete setup.

## Build from Filevine Web

- Read the Filevine Web picker, reconnect flow, and `cp_integration/filevine_web_self_serve.py`.
  Reuse the browser credential form and primary identity update. Preserve Filevine Web's
  staff-only setup permissions.
- Require the firm-admin role in the new provider route and picker. Use the current organization
  scope and an org-level feature toggle with a disabled default. Apply the same gate to reconnect.
- Let the user enter the username, password, and authenticator setup key when the provider uses
  TOTP. Explain that the key comes from authenticator setup. Ask for additional provider fields
  only when the connector requires them.
- Resolve the credential destination from checked provider hosts. Send credentials to the existing
  trusted login component. For Anchor, follow [automatic sign-in setup](anchor-authentication.md).
  Eve stores the identity reference and login name.
  Exclude passwords, authenticator keys, tokens, and session URLs from responses, telemetry,
  artifacts, screenshots, and chat.
- For background Anchor setup, enroll the candidate and enqueue the initial job before returning.
  Keep sign-in, identity checks, and matter discovery out of the setup request. Pass only the
  identity reference and nonsecret setup data to the worker. Show that setup has started.
- Preserve the worker's normal provider authentication and tenant checks during requested discovery
  or import. Compare the native tenant with any known tenant and the saved tenant on reconnect.
  Keep the old link until the job's normal reconnect checks pass.
  Save provider config and the new primary link together. Preserve proxy settings and other provider
  config on reconnect. Treat a redelivered job for the saved identity as complete when the link and
  import committed together. Keep the linked identity and review unlinked candidates before cleanup.
- Read the connector's supported entry points before adding any post-connect action. Use the
  provider's verified discovery path for requests that include discovery. Connect only the CRM and
  any explicitly supported DMS. Case-dump and document jobs have their own prerequisites.

## Select the login method

Choose **Native login** or **SSO** before enrollment. For SSO, record the identity provider.
If several methods fit and the request does not identify one, ask which login the selected
account uses.

For SSO, confirm the button and whether it opens a new tab. Bind enrollment to an Anchor flow
that selects that button. Verify the identity, auth option, and published task version in the target
deployment. Compare the published source digest with the reviewed source or its documented build output.
Submit credentials and MFA only on verified identity-provider origins. Use a fixed error if an
expected prompt is missing. Keep credential reads inside Anchor and preserve all password characters
through the form, JSON request, and field fill, including spaces and special characters.
Preserve the task's masked-field safeguard without recording its value.

## Check the setup configuration

Use offline vendor fixtures to check the Settings picker, credential form, and setup route.
Check firm-admin access, the disabled toggle, enrollment metadata,
reconnect safeguards, and redaction. Confirm that the saved CRM and auth rows belong
to the selected Eve organization. Confirm that setup starts only the jobs in scope.
For background setup, verify that the route returns after enrollment and dispatch. Check that the
setup UI distinguishes configuration acceptance from background job completion. Preserve normal
worker authentication and discovery behavior. Keep terminal vendor diagnostics safe.

Fixtures establish configured contract coverage. They do not establish successful live enrollment or reconnect.
Without direct retained evidence, mark these live behaviors **NOT TESTED**: form sign-in, browser field fill with spaces and special characters, and wrong-tenant reconnect.
Carry these limits into final checks and the summary. They do not block configuration-only completion.

Do not run a fresh login, reauthenticate an identity, or read a protected endpoint solely to prove login.
Do not require an MFA challenge or native-tenant proof for the factory setup handoff.
Record the configured enrollment mode and saved Eve organization link from metadata.
Keep login **not tested** even when configuration checks pass. Actual data stages retain their
normal provider reads and tenant-scope checks.

## CloudLex Web example

The CloudLex self-serve form uses Microsoft SSO. Configure the reviewed Microsoft workflow for
`https://app.cloudlex.net` and **Login with Microsoft**. Preserve its credential-origin safeguard:
credentials go only to `https://login.microsoftonline.com`. Setup does not require a fresh identity
login or a protected tenant read.

During requested data jobs, preserve the existing Anchor auth retries, timeouts, and credential-refusal behavior.

During discovery, get the firm ID from CloudLex's authenticated user-role read. Use the Eve firm time zone for a new
connection. Use Eve's Pacific default when the organization has no time zone. Preserve the saved
firm ID and time zone on reconnect. Enqueue initial setup and discovery as background work.
Use the guarded CloudLex listing and import path to create inactive matters. Keep activation and
document sync separate from initial discovery.
