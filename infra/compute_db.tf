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
  user_data_replace_on_change = false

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

  user_data = templatefile("${path.module}/templates/user_data.sh.tftpl", {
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
  })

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
