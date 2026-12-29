###############################################################################
# Bootstrap – creates the S3 bucket and DynamoDB table used by the Terraform
# remote backend.  Run this ONCE manually with local state before switching
# all other modules to the S3 backend.
#
# Usage:
#   cd terraform/bootstrap
#   terraform init
#   terraform apply
###############################################################################

terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.40"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

data "aws_caller_identity" "current" {}

locals {
  bucket_name = "tkt-tfstate-${data.aws_caller_identity.current.account_id}"
  table_name  = "tkt-tfstate-lock"
}

resource "aws_s3_bucket" "tfstate" {
  bucket = local.bucket_name

  # Prevent accidental destroy of state
  lifecycle {
    prevent_destroy = true
  }

  tags = {
    Project     = "TicketDesk"
    Purpose     = "Terraform remote state"
    Environment = var.environment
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

resource "aws_dynamodb_table" "tfstate_lock" {
  name         = local.table_name
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "LockID"

  attribute {
    name = "LockID"
    type = "S"
  }

  tags = {
    Project = "TicketDesk"
    Purpose = "Terraform state locking"
  }
}

output "state_bucket_name" {
  value = aws_s3_bucket.tfstate.bucket
}

output "lock_table_name" {
  value = aws_dynamodb_table.tfstate_lock.name
}

variable "aws_region"  { default = "ap-south-1" }
variable "environment" { default = "dev" }
