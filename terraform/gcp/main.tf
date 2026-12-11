# ------------------------------------------
# ENABLE GOOGLE CLOUD SERVICES
# ------------------------------------------

# Enable the API required to use Cloud Run.
resource "google_project_service" "cloud_run" {
  project = var.project_id
  service = "run.googleapis.com"

  disable_on_destroy = false
}

# Enable the API required to store Docker images.
resource "google_project_service" "artifact_registry" {
  project = var.project_id
  service = "artifactregistry.googleapis.com"

  disable_on_destroy = false
}

# ------------------------------------------
# ARTIFACT REGISTRY
# ------------------------------------------

# Create a repository to store the Docker
# container image for our Streamlit dashboard.
resource "google_artifact_registry_repository" "dwts_repo" {
  location      = var.region
  repository_id = "${var.project_name}-${var.environment}"
  description   = "Docker images for Dancing with the Data"
  format        = "DOCKER"

  labels = {
    project     = var.project_name
    environment = var.environment
  }

  # Ensure the required API is enabled first.
  depends_on = [
    google_project_service.artifact_registry
  ]
}

# ------------------------------------------
# CLOUD RUN SERVICE
# ------------------------------------------

# Create the serverless hosting service
# that would run our Streamlit application.
resource "google_cloud_run_v2_service" "dwts_app" {
  name     = "${var.project_name}-${var.environment}"
  location = var.region

  # Allow incoming traffic from the internet.
  ingress = "INGRESS_TRAFFIC_ALL"

  # Allow Terraform to remove the service
  # when the infrastructure is no longer needed.
  deletion_protection = false

  labels = {
    project     = var.project_name
    environment = var.environment
  }

  template {

    # Configure automatic scaling based on demand.
    scaling {
      min_instance_count = var.min_instances
      max_instance_count = var.max_instances
    }

    containers {

      # Specify the Docker image containing
      # our Streamlit application.
      image = var.container_image

      # Configure the application port.
      ports {
        container_port = var.app_port
      }

      # Allocate computing resources.
      resources {
        limits = {
          cpu    = var.cpu
          memory = var.memory
        }
      }
    }

    # Allow longer connections for interactive
    # Streamlit sessions and WebSocket traffic.
    timeout = "3600s"
  }

  # Ensure the required services and repository
  # exist before creating the Cloud Run service.
  depends_on = [
    google_project_service.cloud_run,
    google_artifact_registry_repository.dwts_repo
  ]
}

# ------------------------------------------
# PUBLIC APPLICATION ACCESS
# ------------------------------------------

# Allow visitors to access the dashboard
# without requiring a Google Cloud account.
resource "google_cloud_run_v2_service_iam_member" "public_access" {
  project  = var.project_id
  location = google_cloud_run_v2_service.dwts_app.location
  name     = google_cloud_run_v2_service.dwts_app.name

  role   = "roles/run.invoker"
  member = "allUsers"
}