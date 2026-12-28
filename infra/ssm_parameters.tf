# ==============================================================================
# AWS SSM Parameter Store (SecureString) — Runtime Secrets
# - POSTGRES_PASSWORD and JWT_SECRET are auto-generated with high entropy.
# - ADMIN_EMAIL, ADMIN_PASSWORD, and TS_AUTHKEY start as placeholders and should
#   be updated out-of-band via AWS CLI / Console (Terraform ignores value edits).
# ==============================================================================

locals {
  ssm_prefix = "/${var.project_name}/${var.environment}"
  computed_public_site = (
    var.public_domain != "" ? var.public_domain : (
      var.enable_public_https ? "${var.project_name}-${var.environment}-${replace(aws_eip.app[0].public_ip, ".", "-")}.sslip.io" : ":80"
    )
  )
}

resource "aws_ssm_parameter" "public_site" {
  name        = "${local.ssm_prefix}/PUBLIC_SITE"
  description = "Public hostname served by Caddy with automatic Let's Encrypt HTTPS"
  type        = "String"
  value       = local.computed_public_site
}

resource "random_password" "postgres_password" {
  length  = 32
  special = false
}

resource "random_password" "jwt_secret" {
  length  = 48
  special = false
}

resource "random_string" "admin_portal_suffix" {
  length  = 12
  special = false
  upper   = false
}

resource "aws_ssm_parameter" "admin_portal_slug" {
  # checkov:skip=CKV_AWS_337:Encrypted with free AWS-managed SSM KMS key to avoid $1/mo CMK overhead.
  name        = "${local.ssm_prefix}/ADMIN_PORTAL_SLUG"
  description = "Secret non-obvious URL slug for the private Admin Telemetry Console"
  type        = "SecureString"
  value       = "ops-${random_string.admin_portal_suffix.result}"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "postgres_password" {
  # checkov:skip=CKV_AWS_337:Encrypted with free AWS-managed SSM KMS key to avoid $1/mo CMK overhead.
  name        = "${local.ssm_prefix}/POSTGRES_PASSWORD"
  description = "PostgreSQL 17 database password for SetAndZip"
  type        = "SecureString"
  value       = random_password.postgres_password.result

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "jwt_secret" {
  # checkov:skip=CKV_AWS_337:Encrypted with free AWS-managed SSM KMS key to avoid $1/mo CMK overhead.
  name        = "${local.ssm_prefix}/JWT_SECRET"
  description = "HMAC signing secret for SetAndZip JWT session cookies"
  type        = "SecureString"
  value       = random_password.jwt_secret.result

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "admin_email" {
  # checkov:skip=CKV_AWS_337:Encrypted with free AWS-managed SSM KMS key to avoid $1/mo CMK overhead.
  name        = "${local.ssm_prefix}/ADMIN_EMAIL"
  description = "Initial admin account email (update via AWS CLI/Console before first deploy)"
  type        = "SecureString"
  value       = "admin@setandzip.dev"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "admin_password" {
  # checkov:skip=CKV_AWS_337:Encrypted with free AWS-managed SSM KMS key to avoid $1/mo CMK overhead.
  name        = "${local.ssm_prefix}/ADMIN_PASSWORD"
  description = "Initial admin account password (update via AWS CLI/Console before first deploy)"
  type        = "SecureString"
  value       = "ChangeMeImmediately123!"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "ts_authkey" {
  # checkov:skip=CKV_AWS_337:Encrypted with free AWS-managed SSM KMS key to avoid $1/mo CMK overhead.
  name        = "${local.ssm_prefix}/TS_AUTHKEY"
  description = "Tailscale reusable auth key for private tailnet access (update via AWS CLI/Console)"
  type        = "SecureString"
  value       = "PLACEHOLDER_REPLACE_ME"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "cookie_secure" {
  name        = "${local.ssm_prefix}/COOKIE_SECURE"
  description = "Set true when using Tailscale/HTTPS; set false if testing strictly over HTTP SSM port-forward"
  type        = "String"
  value       = var.environment == "prod" ? "true" : "false"

  lifecycle {
    ignore_changes = [value]
  }
}

resource "aws_ssm_parameter" "allow_public_signup" {
  name        = "${local.ssm_prefix}/ALLOW_PUBLIC_SIGNUP"
  description = "Toggle self-registration ('false' in private mode, 'true' when opening publicly)"
  type        = "String"
  value       = var.allow_public_signup

  lifecycle {
    ignore_changes = [value]
  }
}
