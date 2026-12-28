# ==============================================================================
# PROD Environment Infrastructure Configuration (il-central-1)
# Deployed from the `prod` branch (recommended: enable GitHub Environment
# manual approval gate on the `prod` environment).
# ==============================================================================

project_name             = "setandzip"
environment              = "prod"
aws_region               = "il-central-1"
github_repo              = "migor1/packme_website"
github_deploy_branch     = "prod"

vpc_cidr                 = "10.30.0.0/16"
subnet_cidr              = "10.30.1.0/24"

instance_type            = "t4g.small"
root_volume_size_gb      = 25
pgdata_volume_size_gb    = 30
backup_retention_days    = 30

tailscale_hostname       = "setandzip-prod"
allow_public_signup      = "true"
monthly_budget_limit_usd = "30"
