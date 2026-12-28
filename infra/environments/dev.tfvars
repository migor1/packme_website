# ==============================================================================
# DEV Environment Infrastructure Configuration (il-central-1)
# Cost-optimized for development (~$13.30/mo 24/7, or ~$3.50/mo when stopped).
# Deployed automatically from the `dev` branch.
# ==============================================================================

project_name             = "setandzip"
environment              = "dev"
aws_region               = "il-central-1"
github_repo              = "migor1/packme_website"
github_deploy_branch     = "dev"

vpc_cidr                 = "10.20.0.0/16"
subnet_cidr              = "10.20.1.0/24"

instance_type            = "t4g.micro"
root_volume_size_gb      = 15
pgdata_volume_size_gb    = 10
backup_retention_days    = 14

tailscale_hostname       = "setandzip-dev"
allow_public_signup      = "true"
monthly_budget_limit_usd = "15"
