# ------------------------------------------
# ELASTIC BEANSTALK APPLICATION
# ------------------------------------------

# Create the logical application that organizes
# our AWS deployment environments.
resource "aws_elastic_beanstalk_application" "dwts_app" {
  name        = var.project_name
  description = "Dancing with the Data Streamlit dashboard"
}

# ------------------------------------------
# IAM ROLE
# ------------------------------------------

# Allow EC2 instances to assume an IAM role
# when running our application.
resource "aws_iam_role" "dwts_ec2_role" {
  name = "${var.project_name}-${var.environment}-ec2-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [{
      Effect = "Allow"

      Principal = {
        Service = "ec2.amazonaws.com"
      }

      Action = "sts:AssumeRole"
    }]
  })
}

# Give the EC2 instance the permissions needed
# to operate as an Elastic Beanstalk web server.
resource "aws_iam_role_policy_attachment" "dwts_web_policy" {
  role       = aws_iam_role.dwts_ec2_role.name
  policy_arn = "arn:aws:iam::aws:policy/AWSElasticBeanstalkWebTier"
}

# Connect the IAM role to the EC2 instance.
resource "aws_iam_instance_profile" "dwts_profile" {
  name = "${var.project_name}-${var.environment}-profile"
  role = aws_iam_role.dwts_ec2_role.name
}

# ------------------------------------------
# PYTHON PLATFORM
# ------------------------------------------

# Find a supported Elastic Beanstalk platform
# that uses our selected Python version.
data "aws_elastic_beanstalk_solution_stack" "python" {
  most_recent = true

  name_regex = "^64bit Amazon Linux 2023 v.* running Python ${replace(var.python_version, ".", "\\.")}$"
}

# ------------------------------------------
# ELASTIC BEANSTALK ENVIRONMENT
# ------------------------------------------

# Create the hosting environment that would
# run our Streamlit dashboard.
resource "aws_elastic_beanstalk_environment" "dwts_environment" {
  name        = "${var.project_name}-${var.environment}"
  application = aws_elastic_beanstalk_application.dwts_app.name

  solution_stack_name = data.aws_elastic_beanstalk_solution_stack.python.name

  # Use a web server environment.
  tier = "WebServer"

  # Use one EC2 instance rather than a load-balanced
  # environment to reduce infrastructure costs.
  setting {
    namespace = "aws:elasticbeanstalk:environment"
    name      = "EnvironmentType"
    value     = "SingleInstance"
  }

  # Select the EC2 instance size.
  setting {
    namespace = "aws:ec2:instances"
    name      = "InstanceTypes"
    value     = var.instance_type
  }

  # Assign the IAM instance profile.
  setting {
    namespace = "aws:autoscaling:launchconfiguration"
    name      = "IamInstanceProfile"
    value     = aws_iam_instance_profile.dwts_profile.name
  }

  # Tell the Elastic Beanstalk proxy which
  # port our Streamlit application uses.
  setting {
    namespace = "aws:elasticbeanstalk:application:environment"
    name      = "PORT"
    value     = tostring(var.app_port)
  }

  # Ensure permissions are configured before
  # creating the hosting environment.
  depends_on = [
    aws_iam_role_policy_attachment.dwts_web_policy
  ]
}