# Anchor automatic sign-in

Bind the selected identity to the requested organization, login origin, and native or SSO login method.

## Enroll

- Use Anchor Dynamic Auth or a credential-backed Anchor flow configured for automatic login and required MFA.
- For an Anchor-hosted Dynamic Auth link, set `authMethod` to `dynauth` explicitly.
  Let the operator enter credentials and complete any MFA prompts in Anchor.
- Record a setup gap if enrollment uses a manual-only profile or Anchor reports `automatable: false`.
- Preserve the active connection and its saved profile while configuring a replacement.

## Confirm the tenant

Complete setup after credential-backed enrollment and a successful protected read for the expected CRM tenant.
Anchor can reuse a valid saved profile for this read. Continue the requested inventory or discovery after the tenant matches.
On reconnect, keep the current link until the candidate reaches the expected tenant.
If Anchor returns HTTP 412 immediately after enrollment, retry once on the same identity and record both results.
Record the enrollment mode, identity reference, auth option or task version when available, and the tenant result.
Keep credentials, MFA material, and reusable session data inside Anchor.

[Anchor identity documentation](https://docs.anchorbrowser.io/essentials/authenticated-applications)
