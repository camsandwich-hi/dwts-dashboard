# ------------------------------------------
# TERRAFORM CONFIGURATION
# ------------------------------------------

terraform {
  # Require Terraform version 1.5 or newer.
  required_version = ">= 1.5.0"

  # Specify the AWS provider needed to manage
  # Amazon Web Services infrastructure.
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

# ------------------------------------------
# AWS PROVIDER
# ------------------------------------------

provider "aws" {
  # Select the AWS region where the application
  # would be deployed.
  region = var.aws_region

  # Apply identifying tags to supported AWS resources.
  default_tags {
    tags = {
      project     = var.project_name
      environment = var.environment
      managed_by  = "Terraform"
    }
  }
}