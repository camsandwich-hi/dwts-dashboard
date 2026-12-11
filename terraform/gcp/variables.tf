# ------------------------------------------
# GOOGLE CLOUD PROJECT
# ------------------------------------------

# Identifies the Google Cloud project where
# the infrastructure would be deployed.
variable "project_id" {
  description = "Google Cloud project ID"
  type        = string
}

# Determines the geographic deployment region.
variable "region" {
  description = "Google Cloud deployment region"
  type        = string
  default     = "us-central1"
}

# ------------------------------------------
# PROJECT SETTINGS
# ------------------------------------------

# Identifies the DWTS dashboard application.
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
# CONTAINER SETTINGS
# ------------------------------------------

# Specifies the Docker container image that
# Cloud Run would use to launch the application.
variable "container_image" {
  description = "Container image URI in Artifact Registry"
  type        = string
}

# Specifies the port used by Streamlit.
variable "app_port" {
  description = "Application container port"
  type        = number
  default     = 8080
}

# ------------------------------------------
# COMPUTING RESOURCES
# ------------------------------------------

# Determines the CPU capacity of each container.
variable "cpu" {
  description = "CPU allocation per container"
  type        = string
  default     = "1"
}

# Determines the memory available to each container.
variable "memory" {
  description = "Memory allocation per container"
  type        = string
  default     = "1Gi"
}

# Allow Cloud Run to scale to zero when
# nobody is using the dashboard.
variable "min_instances" {
  description = "Minimum number of container instances"
  type        = number
  default     = 0
}

# Limit scaling to help control potential costs.
variable "max_instances" {
  description = "Maximum number of container instances"
  type        = number
  default     = 2
}