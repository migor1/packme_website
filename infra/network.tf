# ==============================================================================
# Network Layer: Single-Host FinOps Architecture (No NAT Gateway Cost)
# EC2 sits in a public subnet with an explicit Elastic IP; Security Group allows
# only HTTP (80, ACME/redirect) & HTTPS (443) inbound and scoped outbound ports.
# ==============================================================================

resource "aws_vpc" "main" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name = "${var.project_name}-${var.environment}-vpc"
  }
}

resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name = "${var.project_name}-${var.environment}-igw"
  }
}

resource "aws_subnet" "app_public" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = var.subnet_cidr
  availability_zone       = "${var.aws_region}a"
  map_public_ip_on_launch = false

  tags = {
    Name = "${var.project_name}-${var.environment}-subnet-a"
  }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.igw.id
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-rt"
  }
}

resource "aws_route_table_association" "app_public" {
  subnet_id      = aws_subnet.app_public.id
  route_table_id = aws_route_table.public.id
}

# Scoped Security Group:
# No SSH (22) and no Postgres (5432) exposed to the internet; only Caddy HTTP/HTTPS inbound
# when enable_public_https is true, plus explicit outbound ports (no unrestricted -1 egress).
resource "aws_security_group" "app_zero_inbound" {
  name        = "${var.project_name}-${var.environment}-zero-inbound-sg"
  description = "Zero inbound rules (private dev mode via Tailscale + SSM only); outbound allowed."
  vpc_id      = aws_vpc.main.id

  egress {
    description = "Outbound HTTPS for AWS SSM, ECR, S3, Docker Hub, Lets Encrypt, and apt"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description = "Outbound HTTP for Ubuntu apt security mirrors and OCSP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description = "Outbound DNS (UDP)"
    from_port   = 53
    to_port     = 53
    protocol    = "udp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description = "Outbound DNS (TCP)"
    from_port   = 53
    to_port     = 53
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description = "Outbound NTP time sync"
    from_port   = 123
    to_port     = 123
    protocol    = "udp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description = "Optional outbound Tailscale WireGuard UDP"
    from_port   = 41641
    to_port     = 41641
    protocol    = "udp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-zero-inbound-sg"
  }
}

# Optional Public HTTPS (Caddy automatic Let's Encrypt TLS on 80/443; SSH 22 & Postgres 5432 stay closed)
resource "aws_eip" "app" {
  count    = var.enable_public_https ? 1 : 0
  instance = aws_instance.app.id
  domain   = "vpc"

  tags = {
    Name = "${var.project_name}-${var.environment}-eip"
  }
}

resource "aws_vpc_security_group_ingress_rule" "app_http" {
  # checkov:skip=CKV_AWS_260:Port 80 is required for Caddy Let's Encrypt ACME HTTP-01 challenge and immediately redirects to HTTPS 443.
  count             = var.enable_public_https ? 1 : 0
  security_group_id = aws_security_group.app_zero_inbound.id
  description       = "HTTP (ACME TLS challenge & redirect to HTTPS via Caddy)"
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 80
  to_port           = 80
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "app_https" {
  count             = var.enable_public_https ? 1 : 0
  security_group_id = aws_security_group.app_zero_inbound.id
  description       = "HTTPS (SetAndZip web app via Caddy)"
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"
}
