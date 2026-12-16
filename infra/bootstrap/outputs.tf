output "tfstate_bucket_name" {
  description = "Set this as GitHub Repository Variable TF_STATE_BUCKET."
  value       = aws_s3_bucket.tfstate.id
}

output "gha_terraform_role_arn" {
  description = "Set this as GitHub Repository Secret AWS_TERRAFORM_ROLE_ARN."
  value       = aws_iam_role.gha_terraform.arn
}

output "oidc_provider_arn" {
  description = "ARN of the GitHub OIDC provider in AWS IAM."
  value       = local.oidc_provider_arn
}
