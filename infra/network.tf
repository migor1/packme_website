# ==============================================================================
# Network Layer: Zero-Inbound Private Dev Mode (No NAT Gateway Cost)
# EC2 sits in a public subnet for free outbound access (SSM, ECR, Tailscale DERP)
# while its Security Group enforces ZERO inbound rules from the public internet.
# ==============================================================================

data "aws_availability_zones" "available" {
  state = "available"
}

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
  availability_zone       = data.aws_availability_zones.available.names[0]
  map_public_ip_on_launch = true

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

# Zero-Inbound Security Group:
# No SSH (22), no HTTP (80), no HTTPS (443), no Postgres (5432) exposed to the internet.
# Access happens exclusively over Tailscale (outbound WireGuard/DERP) or AWS SSM Session Manager.
resource "aws_security_group" "app_zero_inbound" {
  name        = "${var.project_name}-${var.environment}-zero-inbound-sg"
  description = "Zero inbound rules (private dev mode via Tailscale + SSM only); outbound allowed."
  vpc_id      = aws_vpc.main.id

  egress {
    description = "Allow outbound HTTPS/DNS/WireGuard for SSM, ECR, S3, apt, and Tailscale"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-zero-inbound-sg"
  }
}
