terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

variable "aws_region" {
  description = "AWS region in which to deploy resources."
  type        = string
  default     = "eu-central-1"
}

output "bucket_name" {
  value = module.s3_bucket.s3_bucket_id
}
