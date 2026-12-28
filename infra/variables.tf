variable "project_name" {
  type        = string
  default     = "setandzip"
  description = "Short project identifier used for naming AWS resources."
}

variable "environment" {
  type        = string
  default     = "dev"
  description = "Deployment environment (dev or prod)."

  validation {
    condition     = contains(["dev", "prod"], var.environment)
    error_message = "environment must be either 'dev' or 'prod'."
  }
}

variable "vpc_cidr" {
  type        = string
  default     = "10.20.0.0/16"
  description = "VPC CIDR block (use distinct CIDRs per environment, e.g. 10.20.0.0/16 for dev, 10.30.0.0/16 for prod)."
}

variable "subnet_cidr" {
  type        = string
  default     = "10.20.1.0/24"
  description = "App subnet CIDR block inside vpc_cidr."
}

variable "github_deploy_branch" {
  type        = string
  default     = "dev"
  description = "Git branch authorized to assume this environment's GitHub Actions OIDC deploy role."
}

variable "allow_public_signup" {
  type        = string
  default     = "true"
  description = "Initial SSM value for ALLOW_PUBLIC_SIGNUP ('false' for private dev, flip to 'true' when opening prod)."
}

variable "aws_region" {
  type        = string
  default     = "il-central-1"
  description = "Primary AWS region (Tel Aviv — lowest latency in Israel)."
}

variable "github_repo" {
  type        = string
  default     = "migor1/packme_website"
  description = "GitHub repository (owner/repo) permitted for OIDC app deployments."
}

variable "instance_type" {
  type        = string
  default     = "t4g.small"
  description = "AWS Graviton (ARM64) EC2 instance type co-hosting FastAPI + PostgreSQL 17 + Caddy + Tailscale."
}

variable "root_volume_size_gb" {
  type        = number
  default     = 20
  description = "Root EBS gp3 volume size in GiB for OS and Docker images."
}

variable "pgdata_volume_size_gb" {
  type        = number
  default     = 20
  description = "Dedicated persistent EBS gp3 volume size in GiB for PostgreSQL 17 data (/mnt/pgdata)."
}

variable "backup_retention_days" {
  type        = number
  default     = 30
  description = "Days to retain nightly pg_dump backups in S3."
}

variable "tailscale_hostname" {
  type        = string
  default     = "setandzip-dev"
  description = "Tailscale node hostname (reachable at https://<hostname>.<your-tailnet>.ts.net)."
}

variable "enable_public_https" {
  type        = bool
  default     = true
  description = "Attach an Elastic IP and open ports 80/443 for automatic Let's Encrypt HTTPS via Caddy."
}

variable "public_domain" {
  type        = string
  default     = ""
  description = "Optional custom DNS domain (e.g. dev.setandzip.com). When empty and enable_public_https=true, defaults to setandzip-<env>-<eip>.sslip.io."
}

variable "enable_github_deploy_role" {
  type        = bool
  default     = true
  description = "Create least-privilege GitHub Actions OIDC deploy role (requires GitHub OIDC provider from infra/bootstrap)."
}

variable "monthly_budget_limit_usd" {
  type        = string
  default     = "15"
  description = "Monthly FinOps AWS Budget alert threshold in USD."
}

variable "budget_alert_email" {
  type        = string
  default     = ""
  description = "Email address for AWS Budget alerts. Leave empty to skip creating the budget resource."
}
