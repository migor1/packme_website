# ==============================================================================
# Compute & Self-Hosted PostgreSQL Storage:
# Single Graviton t4g.small EC2 (Ubuntu 24.04 ARM64) + Persistent EBS gp3 Volume
# ==============================================================================

data "aws_ami" "ubuntu_arm64" {
  most_recent = true
  owners      = ["099720109477"] # Canonical

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-arm64-server-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }

  filter {
    name   = "architecture"
    values = ["arm64"]
  }
}

# Dedicated persistent EBS gp3 volume for PostgreSQL 17 (/mnt/pgdata)
# Survives EC2 instance replacements so database state is never lost.
resource "aws_ebs_volume" "pgdata" {
  # checkov:skip=CKV_AWS_189:Encrypted with free AWS-managed KMS key to avoid $1/mo CMK overhead.
  availability_zone = aws_subnet.app_public.availability_zone
  size              = var.pgdata_volume_size_gb
  type              = "gp3"
  encrypted         = true

  tags = {
    Name = "${var.project_name}-${var.environment}-pgdata"
  }

  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_instance" "app" {
  # checkov:skip=CKV_AWS_88:Single-host FinOps architecture uses public EIP + Caddy TLS to avoid $32/mo NAT Gateway + $18/mo ALB.
  # checkov:skip=CKV_AWS_126:Uses free 5-min CloudWatch monitoring rather than paid 1-min detailed monitoring.
  # checkov:skip=CKV_AWS_135:Graviton t4g instances are EBS-optimized by default; setting flag post-provision forces EC2 replacement.
  ami                         = data.aws_ami.ubuntu_arm64.id
  instance_type               = var.instance_type
  subnet_id                   = aws_subnet.app_public.id
  vpc_security_group_ids      = [aws_security_group.app_zero_inbound.id]
  iam_instance_profile        = aws_iam_instance_profile.ec2_app.name
  associate_public_ip_address = true
  disable_api_termination     = var.environment == "prod"
  user_data_replace_on_change = false

  lifecycle {
    # Prevent routine Canonical Ubuntu AMI updates or deploy-script edits from replacing/restarting the live host
    # (deploy-stack.yml syncs docker-compose, Caddyfile, backup_pg.sh, and deploy_ec2.sh on every SSM deploy)
    ignore_changes = [ami, user_data, user_data_base64]
  }

  # Enforce IMDSv2 for security hardening
  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 2
  }

  root_block_device {
    volume_size           = var.root_volume_size_gb
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }

  # Gzip-compressed user_data stays well under EC2's 16 KB limit (natively decompressed by Ubuntu cloud-init)
  user_data_base64 = base64gzip(templatefile("${path.module}/templates/user_data.sh.tftpl", {
    aws_region          = var.aws_region
    environment         = var.environment
    ssm_prefix          = local.ssm_prefix
    backup_s3_bucket    = aws_s3_bucket.pg_backups.id
    tailscale_hostname  = var.tailscale_hostname
    ebs_vol_id_no_dash  = replace(aws_ebs_volume.pgdata.id, "-", "")
    compose_b64         = base64encode(file("${path.module}/../deploy/docker-compose.yml"))
    caddyfile_b64       = base64encode(file("${path.module}/../deploy/Caddyfile"))
    tailscale_serve_b64 = base64encode(file("${path.module}/../deploy/tailscale/serve.json"))
    backup_script_b64   = base64encode(file("${path.module}/../deploy/scripts/backup_pg.sh"))
    deploy_script_b64   = base64encode(file("${path.module}/../deploy/scripts/deploy_ec2.sh"))
  }))

  tags = {
    Name = "${var.project_name}-${var.environment}-host"
  }

  depends_on = [
    aws_iam_role_policy.ec2_app_least_privilege,
    aws_iam_role_policy_attachment.ec2_ssm_core,
    aws_ssm_parameter.postgres_password,
    aws_ssm_parameter.jwt_secret,
    aws_ssm_parameter.admin_email,
    aws_ssm_parameter.admin_password,
    aws_ssm_parameter.ts_authkey,
    aws_ssm_parameter.cookie_secure,
    aws_ssm_parameter.allow_public_signup,
    aws_ssm_parameter.admin_portal_slug,
  ]
}

resource "aws_volume_attachment" "pgdata" {
  device_name = "/dev/sdf"
  volume_id   = aws_ebs_volume.pgdata.id
  instance_id = aws_instance.app.id
}

# --- Free-Tier EC2 Auto-Recovery & Optional Ops Alerts ($0/mo) ---

resource "aws_sns_topic" "ops_alerts" {
  # checkov:skip=CKV_AWS_26:Standard SNS topic used by CloudWatch Alarms & backup script without $1/mo KMS CMK overhead.
  count = var.budget_alert_email != "" ? 1 : 0
  name  = "${var.project_name}-${var.environment}-ops-alerts"
}

resource "aws_sns_topic_subscription" "ops_alerts_email" {
  count     = var.budget_alert_email != "" ? 1 : 0
  topic_arn = aws_sns_topic.ops_alerts[0].arn
  protocol  = "email"
  endpoint  = var.budget_alert_email
}

resource "aws_cloudwatch_metric_alarm" "ec2_auto_recover" {
  alarm_name          = "${var.project_name}-${var.environment}-ec2-system-recover"
  alarm_description   = "Automatically recover EC2 host if underlying AWS hardware fails (Free Tier)"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 2
  metric_name         = "StatusCheckFailed_System"
  namespace           = "AWS/EC2"
  period              = 60
  statistic           = "Maximum"
  threshold           = 0
  treat_missing_data  = "notBreaching"

  dimensions = {
    InstanceId = aws_instance.app.id
  }

  alarm_actions = concat(
    ["arn:aws:automate:${var.aws_region}:ec2:recover"],
    var.budget_alert_email != "" ? [aws_sns_topic.ops_alerts[0].arn] : []
  )
}
