# Cloudflare Access Terraform

This Terraform stack creates one Cloudflare Zero Trust Access Application for each app YAML mirrored into `apps/*.yaml` and each platform YAML mirrored into `platform-apps/*.yaml` where Access is enabled.

The GitHub Actions workflow copies root-level `../../apps/*.yaml` into this
directory and `../../platform-access/*.yaml` into `platform-apps/` before
running Terraform so HCP Terraform receives the definitions with the rest of
the configuration.

Access is enabled by default:

```yaml
access:
  enabled: true
```

Opt a public app out with:

```yaml
access:
  enabled: false
```

## Required Cloudflare Token

Create a Cloudflare API token with:

```text
Account -> Access: Apps and Policies -> Edit
Account -> Access: Apps and Policies -> Read
Account -> Access: Organizations, Identity Providers, and Groups -> Edit
Account -> Access: Organizations, Identity Providers, and Groups -> Read
```

Export it locally:

```bash
export CLOUDFLARE_API_TOKEN=...
```

## Configure

Copy the example variables:

```bash
cp terraform.tfvars.example terraform.tfvars
```

Set:

```text
cloudflare_account_id
access_allowed_email
allowed_idp_ids or managed Google identity provider variables
```

### Existing Google Login Method

To reuse an existing Google login method from Cloudflare Zero Trust, set
`allowed_idp_ids` to the login method ID:

```hcl
allowed_idp_ids = ["<google idp id>"]
```

### Terraform-Managed Google Login Method

To let Terraform create the Cloudflare Zero Trust Google login method, set:

```hcl
allowed_idp_ids                  = []
manage_google_identity_provider  = true
google_identity_provider_type    = "google"
google_oauth_client_id           = "<google oauth client id>"
google_oauth_client_secret       = "<google oauth client secret>"
```

For Google Workspace, use:

```hcl
google_identity_provider_type = "google-apps"
google_workspace_domain       = "example.com"
```

The Google OAuth client still has to exist in Google Cloud. Add Cloudflare's
Access callback URL as an authorized redirect URI in that Google OAuth client.

For GitHub Actions, set one repository secret so the workflow can start Terraform
Cloud runs:

```text
TF_API_TOKEN=<Terraform Cloud token>
```

Set the only address that may log in as a second repository secret. It is kept
out of the repo because the repo is public. Without it the workflow stops
before Terraform runs:

```text
ACCESS_ALLOWED_EMAIL=<email of the allowed Google account>
```

Policies with `policy_decision: bypass` stay public. Apps with `managed: false`
are not covered, their policies live in the Cloudflare dashboard.

Set the Cloudflare values as Terraform Cloud workspace variables for the
`cloudflare-access` workspace:

```text
cloudflare_account_id=<account id>
CLOUDFLARE_API_TOKEN=<token with Access Apps and Policies edit access>
```

Then choose one identity provider mode:

```text
allowed_idp_ids=["<google idp id>"]
```

or:

```text
allowed_idp_ids=[]
manage_google_identity_provider=true
google_identity_provider_type=google
google_oauth_client_id=<google oauth client id>
google_oauth_client_secret=<sensitive google oauth client secret>
```

## Run

```bash
rm -rf apps
rm -rf platform-apps
mkdir -p apps
mkdir -p platform-apps
cp ../../apps/*.yaml apps/
cp ../../platform-access/*.yaml platform-apps/
terraform init
terraform plan
terraform apply
```

## Existing Manual Access Apps

If a hostname already has a manually created Cloudflare Access Application, import it before the first apply or remove the manual app from Cloudflare.

Example:

```bash
terraform import \
  'cloudflare_zero_trust_access_application.app["triathlon-race-planner"]' \
  'accounts/<cloudflare_account_id>/<access_application_id>'
```

## Auto Apply

The GitHub Actions workflow in `.github/workflows/cloudflare-access.yaml` starts a
Terraform Cloud run whenever app YAML or Cloudflare Access Terraform changes on
`main`.

Before using automatic applies, configure persistent Terraform state in
`versions.tf`, for example Terraform Cloud. Do not run automatic applies with
throwaway local state.

## Apps With Their Own List Of People

Set `access.own_policy: true` to give an app its own reusable Access policy
instead of the single allowed address. Terraform creates the policy with that
address in it and never touches its rules again: add or remove people in the
Cloudflare dashboard under Zero Trust -> Access controls -> Policies.

## Apps That Verify The Login Themselves

An app with the environment variable `ACCESS_AUD` checks Cloudflare's token
itself. If its Access application is recreated, the tag changes and every login
fails. After each apply the workflow compares both values and fails with the
right tag in the error message (`scripts/check_access_aud.py`).

## Service Token Apps (machine clients)

Set `access.service_token: true` in an app/platform YAML to protect it with a
Terraform-managed Access service token (policy decision `non_identity`) instead
of the Google login, e.g. for an iPhone widget. Optional:
`access.service_token_name`, `access.service_token_duration` (default `forever`).
The Cloudflare API token additionally needs `Access: Service Tokens -> Edit`.

Read the credentials after apply:

```bash
terraform output -json service_token_access_applications   # aud, client_id
terraform output -json service_token_client_secrets        # client_secret
```
