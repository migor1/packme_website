# S3 remote backend with Terraform 1.10+ native S3 state locking (no DynamoDB table needed).
# Bucket and per-environment state key are injected at init time so dev and prod never collide:
#   terraform init -backend-config="bucket=<TF_STATE_BUCKET>" -backend-config="key=setandzip/dev/terraform.tfstate"
#   terraform init -backend-config="bucket=<TF_STATE_BUCKET>" -backend-config="key=setandzip/prod/terraform.tfstate"
terraform {
  backend "s3" {
    region       = "il-central-1"
    encrypt      = true
    use_lockfile = true
  }
}
