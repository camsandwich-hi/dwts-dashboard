# ------------------------------------------
# TERRAFORM OUTPUTS
# ------------------------------------------

# Display the name of the Elastic Beanstalk application.
output "application_name" {
  description = "Name of the DWTS application in AWS"
  value       = aws_elastic_beanstalk_application.dwts_app.name
}

# Display the name of the hosting environment.
output "environment_name" {
  description = "Name of the Elastic Beanstalk environment"
  value       = aws_elastic_beanstalk_environment.dwts_environment.name
}

# Display the public URL of the deployed dashboard.
output "web_app_url" {
  description = "URL for the deployed DWTS dashboard"
  value       = "http://${aws_elastic_beanstalk_environment.dwts_environment.cname}"
}

# Display the region hosting the application.
output "deployment_region" {
  description = "AWS region hosting the application"
  value       = var.aws_region
}