# ------------------------------------------
# AWS REGION
# ------------------------------------------

# Determines the geographic region where
# our AWS resources would be deployed.
variable "aws_region" {
  description = "AWS deployment region"
  type        = string
  default     = "us-east-1"
}

# ------------------------------------------
# PROJECT SETTINGS
# ------------------------------------------

# Identifies the application when naming
# and organizing AWS resources.
variable "project_name" {
  description = "Name of the DWTS dashboard project"
  type        = string
  default     = "dwts-dashboard"
}

# Identifies the deployment environment.
variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "prod"
}

# ------------------------------------------
# APPLICATION SETTINGS
# ------------------------------------------

# The Python runtime used by the application.
variable "python_version" {
  description = "Python version for the application"
  type        = string
  default     = "3.12"
}

# The port on which Streamlit will run.
variable "app_port" {
  description = "Streamlit application port"
  type        = number
  default     = 8501
}

# ------------------------------------------
# COMPUTING RESOURCES
# ------------------------------------------

# Determines the computing capacity of the
# virtual server hosting the application.
variable "instance_type" {
  description = "AWS EC2 instance type"
  type        = string
  default     = "t3.micro"
}