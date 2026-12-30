terraform {
  required_version = ">= 1.10.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.80"
    }
  }

  backend "s3" {
    region       = "il-central-1"
    encrypt      = true
    use_lockfile = true
  }
}

provider "aws" {
  region = "il-central-1"

  default_tags {
    tags = {
      Project     = "packing-app-shared"
      Environment = "shared"
      ManagedBy   = "terraform"
    }
  }
}
