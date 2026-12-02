# Self-serve CRM setup

Let a firm admin connect or reconnect a CRM in Eve Settings → Integrations. Keep the operator
setup handoff for inventory work. This stage configures the product's connection.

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
- In the worker, verify the candidate with a bounded provider read. Compare the native tenant with
  any known tenant and the saved tenant on reconnect. Keep the old link until verification passes.
  Save provider config and the new primary link together. Preserve proxy settings and other provider
  config on reconnect. Treat a redelivered job for the saved identity as complete when the link and
  import committed together. Keep the linked identity and review unlinked candidates before cleanup.
- Read the connector's supported entry points before adding any post-connect action. Use the
  provider's verified discovery path for requests that include discovery. Connect only the CRM and
  any explicitly supported DMS. Case-dump and document jobs have their own prerequisites.

## Select the login method

Choose **Native login** or **SSO** before enrollment. For SSO, record the identity provider.
If several methods fit and the request does not identify one, ask which login the test
account uses.

For SSO, confirm the button and whether it opens a new tab. Bind enrollment to an Anchor flow
that selects that button. Verify the identity, auth option, and published task version in the target
deployment. Compare the published source digest with the reviewed source or its documented build output.
Submit credentials and MFA only on verified identity-provider origins. Use a fixed error if an
expected prompt is missing. Keep credential reads inside Anchor and preserve all password characters
through the form, JSON request, and field fill. Before submit, compare the masked field value inside
the task without recording it. Test spaces and special characters with a synthetic password.

## Verify the setup stage

Exercise the actual Settings picker, credential form, and setup route with synthetic credentials
at the vendor boundary. Check firm-admin access, the disabled toggle, successful enrollment, a
failed or wrong-tenant reconnect, and redaction. Confirm that the saved CRM and auth rows belong
to the selected Eve organization. Confirm that setup starts only the jobs in scope.
For background setup, verify that the route returns after enrollment and dispatch. Check that the
worker opens the browser and follows the job through authentication and discovery. Verify that the
setup UI shows the distinction between acceptance and completion. Check that a terminal failure
records a safe vendor diagnostic.

For a live check, have the user enter dedicated test credentials directly in the authorized
development setup form. Verify the new identity and native tenant through the provider read.
If the operator must sign in interactively, open the credential-backed flow for the selected identity in Anchor.
Confirm its enrollment mode, native tenant, and saved Eve organization link.
Report fresh enrollment and discovery with an existing identity as distinct checks.
If only discovery passes, record fresh enrollment as unverified.

## CloudLex Web example

The CloudLex self-serve form uses Microsoft SSO. Open `https://app.cloudlex.net` and select
**Login with Microsoft**. Wait for the popup to reach `https://login.microsoftonline.com` before
entering credentials. Test this with a fresh identity bound to the Microsoft workflow. An existing
Dynamic Auth identity can validate discovery through a protected read for the expected tenant.

If Anchor returns a recoverable session authentication error, renew the same candidate and retry
once. Use the shared Anchor auth timeouts. Stop on an explicit credential refusal.

Get the firm ID from CloudLex's authenticated user-role read. Use the Eve firm time zone for a new
connection. Use Eve's Pacific default when the organization has no time zone. Preserve the saved
firm ID and time zone on reconnect. Enqueue initial setup and discovery as background work.
Use the guarded CloudLex listing and import path to create inactive matters. Keep activation and
document sync separate from initial discovery.
