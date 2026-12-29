# ==============================================================================
# One-Time Bootstrap: Terraform Remote State S3 Bucket + GitHub OIDC Provider
# Run locally ONCE with your AWS admin credentials before enabling CI/CD.
# ==============================================================================

data "aws_caller_identity" "current" {}

locals {
  state_bucket_name = "${var.project_name}-tfstate-${data.aws_caller_identity.current.account_id}-${var.aws_region}"
  oidc_provider_arn = var.create_oidc_provider ? aws_iam_openid_connect_provider.github[0].arn : "arn:aws:iam::${data.aws_caller_identity.current.account_id}:oidc-provider/token.actions.githubusercontent.com"
}

# --- Remote State Bucket (Native S3 Locking via use_lockfile = true, no DynamoDB needed) ---

resource "aws_s3_bucket" "tfstate" {
  bucket = local.state_bucket_name

  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_s3_bucket_versioning" "tfstate" {
  bucket = aws_s3_bucket.tfstate.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "tfstate" {
  bucket = aws_s3_bucket.tfstate.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_public_access_block" "tfstate" {
  bucket                  = aws_s3_bucket.tfstate.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_policy" "tfstate_tls_only" {
  bucket = aws_s3_bucket.tfstate.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "EnforceTLS"
        Effect    = "Deny"
        Principal = "*"
        Action    = "s3:*"
        Resource = [
          aws_s3_bucket.tfstate.arn,
          "${aws_s3_bucket.tfstate.arn}/*"
        ]
        Condition = {
          Bool = {
            "aws:SecureTransport" = "false"
          }
        }
      }
    ]
  })
}

# --- GitHub Actions OIDC Identity Provider ---

resource "aws_iam_openid_connect_provider" "github" {
  count = var.create_oidc_provider ? 1 : 0

  url             = "https://token.actions.githubusercontent.com"
  client_id_list  = ["sts.amazonaws.com"]
  thumbprint_list = ["6938fd4d98bab03faadb97b34396831e3780aea1", "1c58a3a8518e8759bf075b76b750d4f2df264fcd"]
}

# --- GitHub Actions Terraform Role (PR Plan + Main Apply) ---

resource "aws_iam_role" "gha_terraform" {
  name = "gha-${var.project_name}-terraform-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Federated = local.oidc_provider_arn
        }
        Action = "sts:AssumeRoleWithWebIdentity"
        Condition = {
          StringEquals = {
            "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com"
          }
          StringLike = {
            "token.actions.githubusercontent.com:sub" = [
              "repo:${var.github_repo}:ref:refs/heads/main",
              "repo:${var.github_repo}:ref:refs/heads/dev",
              "repo:${var.github_repo}:ref:refs/heads/prod",
              "repo:${var.github_repo}:environment:dev",
              "repo:${var.github_repo}:environment:prod",
              "repo:${var.github_repo}:pull_request",
              "repo:migor1@58247842/packme_website@1499652605:ref:refs/heads/main",
              "repo:migor1@58247842/packme_website@1499652605:ref:refs/heads/dev",
              "repo:migor1@58247842/packme_website@1499652605:ref:refs/heads/prod",
              "repo:migor1@58247842/packme_website@1499652605:environment:dev",
              "repo:migor1@58247842/packme_website@1499652605:environment:dev@*",
              "repo:migor1@58247842/packme_website@1499652605:environment:prod",
              "repo:migor1@58247842/packme_website@1499652605:environment:prod@*",
              "repo:migor1@58247842/packme_website@1499652605:pull_request"
            ]
          }
        }
      }
    ]
  })
}

resource "aws_iam_role_policy" "gha_terraform_permissions" {
  name = "gha-${var.project_name}-terraform-policy"
  role = aws_iam_role.gha_terraform.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "TerraformStateAccess"
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject",
          "s3:ListBucket"
        ]
        Resource = [
          aws_s3_bucket.tfstate.arn,
          "${aws_s3_bucket.tfstate.arn}/*"
        ]
      },
      {
        Sid    = "ProvisionSetAndZipInfra"
        Effect = "Allow"
        Action = [
          "ec2:*",
          "ecr:*",
          "s3:*",
          "ssm:*",
          "iam:*",
          "budgets:*",
          "cloudwatch:*",
          "sns:*"
        ]
        Resource = "*"
      }
    ]
  })
}
