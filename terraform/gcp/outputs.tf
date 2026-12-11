# ------------------------------------------
# TERRAFORM OUTPUTS
# ------------------------------------------

# Display the name of the Cloud Run service.
output "service_name" {
  description = "Name of the DWTS Cloud Run service"
  value       = google_cloud_run_v2_service.dwts_app.name
}

# Display the public HTTPS URL of the dashboard.
output "web_app_url" {
  description = "URL for the deployed DWTS dashboard"
  value       = google_cloud_run_v2_service.dwts_app.uri
}

# Display the name of the Docker image repository.
output "repository_name" {
  description = "Name of the Artifact Registry repository"
  value       = google_artifact_registry_repository.dwts_repo.repository_id
}

# Display the repository URL used to upload Docker images.
output "repository_url" {
  description = "Artifact Registry Docker repository URL"
  value       = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.dwts_repo.repository_id}"
}

# Display the region hosting the application.
output "deployment_region" {
  description = "Google Cloud deployment region"
  value       = var.region
}