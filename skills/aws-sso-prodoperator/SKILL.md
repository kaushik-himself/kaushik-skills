---
name: aws-sso-prodoperator
description: Check and refresh Eve AWS IAM Identity Center authentication for the ProdOperator role. Use before a task that needs ProdOperator access, when the AWS CLI reports a missing or expired SSO session during such a task, or when the user asks to sign in.
---

# AWS SSO for ProdOperator

1. Check the latest engineering Slack instructions when available. If Slack requires sign-in, say which steps you verified from the Butler checkout and ask for the current instructions.
2. Find the Butler checkout and use its tracked `src/dev/aws/config` as `AWS_CONFIG_FILE` for these commands. On a Cloud machine prepared for Butler, source `/workspace/.butler-env.sh` if the AWS CLI is on the workspace tool path.
3. Check that the `prod` profile selects `ProdOperator`. If it selects another role, stop and confirm the correct profile with the user.

   ```bash
   export AWS_CONFIG_FILE="$PWD/src/dev/aws/config"
   test "$(aws configure get sso_role_name --profile prod)" = ProdOperator
   ```

4. Check the existing session with the verification command below before using ProdOperator. If AWS reports a missing or expired SSO token during the check or later in the task, start one sign-in attempt automatically. Run `aws sso login --profile prod`. On a headless Cloud machine, use `aws sso login --profile prod --no-browser --use-device-code`.
   - Let the user complete device verification. If you launched sign-in for them, capture its output in an owner-only temporary file and give them the local path. Remove that file when sign-in ends.
   - Keep one-time codes, session tokens, and credential files out of chat and Git. If the command needs approval to write the AWS CLI cache, request that approval through the environment.
5. Verify both the account configured for `prod` and the reserved SSO role after sign-in. A successful sign-in message alone does not confirm role access.

   ```bash
   butler_prod_account=$(aws configure get sso_account_id --profile prod)
   test -n "$butler_prod_account" &&
     aws sts get-caller-identity --profile prod \
       --query "Account == '$butler_prod_account' && contains(Arn, 'AWSReservedSSO_ProdOperator_')" \
       --output text
   ```

   The expected output is `True`. Report role access only after this check passes. Resume the original authorized task after verification. If AWS reports a role mismatch, denied access, or a network error, diagnose that error before starting another sign-in.

Use `--profile prod` on commands that the user explicitly requests for production. Butler's local development and application startup use the development profile.
