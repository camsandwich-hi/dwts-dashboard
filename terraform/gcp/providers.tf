# ------------------------------------------
# TERRAFORM CONFIGURATION
# ------------------------------------------

terraform {
  # Require Terraform version 1.5 or newer.
  required_version = ">= 1.5.0"

  # Specify the Google Cloud provider needed
  # to manage GCP infrastructure.
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 7.0"
    }
  }
}

# ------------------------------------------
# GOOGLE CLOUD PROVIDER
# ------------------------------------------

provider "google" {
  # Identify the Google Cloud project where
  # resources would be created.
  project = var.project_id

  # Select the geographic deployment region.
  region = var.region
}