variable "project_name" {
  type        = string
  default     = "setandzip"
  description = "Short project identifier used for resource naming."
}

variable "aws_region" {
  type        = string
  default     = "il-central-1"
  description = "AWS region for the Terraform remote state S3 bucket."
}

variable "github_repo" {
  type        = string
  default     = "migor1/packme_website"
  description = "GitHub repository in owner/repo format allowed to assume the Terraform OIDC role."
}

variable "create_oidc_provider" {
  type        = bool
  default     = true
  description = "Set to false if token.actions.githubusercontent.com OIDC provider already exists in this AWS account."
}
