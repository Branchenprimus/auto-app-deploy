output "protected_access_applications" {
  description = "Cloudflare Access applications managed from apps/*.yaml."
  value = {
    for key, app in cloudflare_zero_trust_access_application.app :
    key => {
      id     = app.id
      name   = app.name
      domain = app.domain
      aud    = app.aud
    }
  }
}

output "managed_google_identity_provider_id" {
  description = "ID of the Terraform-managed Google identity provider, when enabled."
  value       = var.manage_google_identity_provider ? cloudflare_zero_trust_access_identity_provider.google[0].id : null
}

output "service_token_access_applications" {
  description = "Access applications protected by a service token (machine clients)."
  value = {
    for key, app in cloudflare_zero_trust_access_application.service_token :
    key => {
      id        = app.id
      domain    = app.domain
      aud       = app.aud
      client_id = cloudflare_zero_trust_access_service_token.app[key].client_id
    }
  }
}

output "service_token_client_secrets" {
  description = "Client secrets of the service tokens. Read with: terraform output -json service_token_client_secrets"
  sensitive   = true
  value = {
    for key, token in cloudflare_zero_trust_access_service_token.app :
    key => token.client_secret
  }
}
