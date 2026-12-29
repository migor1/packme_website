# ==============================================================================
# IAM Roles:
# 1. EC2 Instance Profile (SSM Session Manager, ECR Pull, SSM Params, S3 Backups)
# 2. GitHub Actions OIDC App Deploy Role (ECR Push + Scoped SSM Run Command)
# ==============================================================================

# --- 1. EC2 Instance Role & Profile ---

resource "aws_iam_role" "ec2_app" {
  name = "${var.project_name}-${var.environment}-ec2-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "ec2_ssm_core" {
  role       = aws_iam_role.ec2_app.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_role_policy" "ec2_app_least_privilege" {
  name = "${var.project_name}-${var.environment}-ec2-policy"
  role = aws_iam_role.ec2_app.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "ECRAuthToken"
        Effect   = "Allow"
        Action   = ["ecr:GetAuthorizationToken"]
        Resource = "*"
      },
      {
        Sid    = "ECRPullAppImage"
        Effect = "Allow"
        Action = [
          "ecr:BatchCheckLayerAvailability",
          "ecr:GetDownloadUrlForLayer",
          "ecr:BatchGetImage"
        ]
        Resource = [aws_ecr_repository.app.arn]
      },
      {
        Sid    = "ReadSetAndZipSSMParameters"
        Effect = "Allow"
        Action = [
          "ssm:GetParameter",
          "ssm:GetParameters",
          "ssm:GetParametersByPath"
        ]
        Resource = [
          "arn:aws:ssm:${var.aws_region}:${data.aws_caller_identity.current.account_id}:parameter${local.ssm_prefix}",
          "arn:aws:ssm:${var.aws_region}:${data.aws_caller_identity.current.account_id}:parameter${local.ssm_prefix}/*"
        ]
      },
      {
        Sid    = "UploadPostgresBackupsToS3"
        Effect = "Allow"
        Action = [
          "s3:PutObject",
          "s3:AbortMultipartUpload",
          "s3:ListBucket"
        ]
        Resource = [
          aws_s3_bucket.pg_backups.arn,
          "${aws_s3_bucket.pg_backups.arn}/pg-backups/*"
        ]
      }
    ]
  })
}

resource "aws_iam_role_policy" "ec2_ops_alerts_publish" {
  count = var.budget_alert_email != "" ? 1 : 0
  name  = "${var.project_name}-${var.environment}-ec2-alerts-policy"
  role  = aws_iam_role.ec2_app.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "PublishBackupFailureAlerts"
        Effect   = "Allow"
        Action   = ["sns:Publish"]
        Resource = [aws_sns_topic.ops_alerts[0].arn]
      }
    ]
  })
}

resource "aws_iam_instance_profile" "ec2_app" {
  name = "${var.project_name}-${var.environment}-ec2-profile"
  role = aws_iam_role.ec2_app.name
}

# --- 2. GitHub Actions OIDC App Deploy Role (Scoped to Environment & Branch) ---

locals {
  github_oidc_provider_arn = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:oidc-provider/token.actions.githubusercontent.com"
}

resource "aws_iam_role" "gha_deploy" {
  count = var.enable_github_deploy_role ? 1 : 0
  name  = "gha-${var.project_name}-${var.environment}-deploy-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Federated = local.github_oidc_provider_arn
        }
        Action = "sts:AssumeRoleWithWebIdentity"
        Condition = {
          StringEquals = {
            "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com"
          }
          StringLike = {
            "token.actions.githubusercontent.com:sub" = [
              "repo:${var.github_repo}:environment:${var.environment}",
              "repo:${var.github_repo}:ref:refs/heads/${var.github_deploy_branch}",
              "repo:migor1@58247842/packme_website@1499652605:environment:${var.environment}",
              "repo:migor1@58247842/packme_website@1499652605:environment:${var.environment}@*",
              "repo:migor1@58247842/packme_website@1499652605:ref:refs/heads/${var.github_deploy_branch}"
            ]
          }
        }
      }
    ]
  })
}

resource "aws_iam_role_policy" "gha_deploy_permissions" {
  count = var.enable_github_deploy_role ? 1 : 0
  name  = "gha-${var.project_name}-${var.environment}-deploy-policy"
  role  = aws_iam_role.gha_deploy[0].id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "ECRLogin"
        Effect   = "Allow"
        Action   = ["ecr:GetAuthorizationToken"]
        Resource = "*"
      },
      {
        Sid    = "ECRPushAppImage"
        Effect = "Allow"
        Action = [
          "ecr:BatchCheckLayerAvailability",
          "ecr:CompleteLayerUpload",
          "ecr:InitiateLayerUpload",
          "ecr:PutImage",
          "ecr:UploadLayerPart",
          "ecr:BatchGetImage",
          "ecr:GetDownloadUrlForLayer"
        ]
        Resource = [aws_ecr_repository.app.arn]
      },
      {
        Sid    = "SSMSendCommandToSetAndZipEC2"
        Effect = "Allow"
        Action = ["ssm:SendCommand"]
        Resource = [
          "arn:aws:ssm:${var.aws_region}::document/AWS-RunShellScript",
          aws_instance.app.arn
        ]
      },
      {
        Sid    = "SSMReadCommandInvocation"
        Effect = "Allow"
        Action = [
          "ssm:GetCommandInvocation",
          "ssm:ListCommandInvocations"
        ]
        Resource = "*"
      }
    ]
  })
}
