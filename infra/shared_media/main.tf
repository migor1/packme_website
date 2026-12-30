# ==============================================================================
# Shared Public Static Media Store (Shared Across dev & prod)
# Generic, brand-agnostic S3 bucket strictly for public demo media (tour/*).
# Completely isolated from private PostgreSQL backups and Terraform state.
# Uses AWS 100 GB/mo free internet egress from Tel Aviv (il-central-1) and can
# later be fronted by Cloudflare CDN (media.donepacking.app) or CloudFront OAC.
# ==============================================================================

data "aws_caller_identity" "current" {}

locals {
  media_bucket_name = "packing-app-media-${data.aws_caller_identity.current.account_id}"
}

resource "aws_s3_bucket" "shared_media" {
  bucket = local.media_bucket_name
}

resource "aws_s3_bucket_server_side_encryption_configuration" "shared_media" {
  bucket = aws_s3_bucket.shared_media.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# Allow read-only bucket policy strictly for public tour/* demo assets; ACLs remain blocked
resource "aws_s3_bucket_public_access_block" "shared_media" {
  bucket                  = aws_s3_bucket.shared_media.id
  block_public_acls       = true
  ignore_public_acls      = true
  block_public_policy     = false
  restrict_public_buckets = false
}

resource "aws_s3_bucket_cors_configuration" "shared_media" {
  bucket = aws_s3_bucket.shared_media.id

  cors_rule {
    allowed_headers = ["*"]
    allowed_methods = ["GET", "HEAD"]
    allowed_origins = ["*"]
    expose_headers  = ["Content-Length", "Content-Range", "Accept-Ranges", "ETag"]
    max_age_seconds = 86400
  }
}

resource "aws_s3_bucket_policy" "shared_media_public_tour" {
  bucket     = aws_s3_bucket.shared_media.id
  depends_on = [aws_s3_bucket_public_access_block.shared_media]

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "DenyInsecureTransport"
        Effect    = "Deny"
        Principal = "*"
        Action    = "s3:*"
        Resource = [
          aws_s3_bucket.shared_media.arn,
          "${aws_s3_bucket.shared_media.arn}/*"
        ]
        Condition = {
          Bool = {
            "aws:SecureTransport" = "false"
          }
        }
      },
      {
        Sid       = "PublicReadOnlyTourAssets"
        Effect    = "Allow"
        Principal = "*"
        Action    = "s3:GetObject"
        Resource  = "${aws_s3_bucket.shared_media.arn}/tour/*"
      }
    ]
  })
}

output "media_bucket_name" {
  description = "Shared S3 bucket for public app demo media (dev + prod)"
  value       = aws_s3_bucket.shared_media.id
}

output "media_base_url" {
  description = "HTTPS base URL for shared static media in il-central-1"
  value       = "https://${aws_s3_bucket.shared_media.bucket_regional_domain_name}"
}
