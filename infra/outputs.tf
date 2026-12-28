output "ec2_instance_id" {
  description = "SetAndZip EC2 instance ID (use for GitHub variable EC2_INSTANCE_ID and SSM port forwarding)."
  value       = aws_instance.app.id
}

output "ecr_repository_url" {
  description = "Private Amazon ECR repository URL for SetAndZip container images."
  value       = aws_ecr_repository.app.repository_url
}

output "ecr_repository_name" {
  description = "Private Amazon ECR repository name (use for GitHub variable ECR_REPOSITORY)."
  value       = aws_ecr_repository.app.name
}

output "pg_backup_bucket_name" {
  description = "Encrypted S3 bucket storing automated daily pg_dump backups."
  value       = aws_s3_bucket.pg_backups.id
}

output "pgdata_ebs_volume_id" {
  description = "Persistent EBS gp3 volume ID mounted at /mnt/pgdata."
  value       = aws_ebs_volume.pgdata.id
}

output "gha_deploy_role_arn" {
  description = "Least-privilege GitHub Actions OIDC deploy role ARN (set as GitHub Secret AWS_DEPLOY_ROLE_ARN)."
  value       = var.enable_github_deploy_role ? aws_iam_role.gha_deploy[0].arn : null
}

output "ssm_parameter_prefix" {
  description = "AWS SSM Parameter Store path prefix for SetAndZip secrets."
  value       = local.ssm_prefix
}

output "ssm_port_forward_command" {
  description = "Fallback zero-public-port command to access SetAndZip locally at http://localhost:8080 via AWS SSM."
  value       = "aws ssm start-session --region ${var.aws_region} --target ${aws_instance.app.id} --document-name AWS-StartPortForwardingSession --parameters '{\"portNumber\":[\"8080\"],\"localPortNumber\":[\"8080\"]}'"
}

output "tailscale_expected_url" {
  description = "Private HTTPS URL once TS_AUTHKEY is populated in SSM Parameter Store."
  value       = "https://${var.tailscale_hostname}.<your-tailnet>.ts.net"
}

output "public_ip" {
  description = "Static Elastic IPv4 address for SetAndZip (when enable_public_https = true)."
  value       = var.enable_public_https ? aws_eip.app[0].public_ip : null
}

output "public_https_url" {
  description = "Public HTTPS URL served automatically by Caddy with Let's Encrypt TLS."
  value       = var.enable_public_https ? "https://${local.computed_public_site}" : null
}
