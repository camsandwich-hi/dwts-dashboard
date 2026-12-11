# Dancing with the Data

An interactive Dancing with the Stars (DWTS) statistics and data visualization dashboard built with Python and Streamlit.

This project was developed as part of DASC 31003 – Cloud Computing at the University of Arkansas.

## Live Application

[View Dancing with the Data](https://app-dwts-dashboard-prod.azurewebsites.net)

The application was successfully deployed to Microsoft Azure on December 11, 2026. The live URL may become unavailable after cloud resources are removed to conserve student credits.

## Project Overview

Dancing with the Data allows users to explore historical Dancing with the Stars results across 35 seasons. The dashboard provides interactive visualizations of contestant performance, professional dancer statistics, judges' scores, competition results, and estimated fan voting trends.

### Dashboard Features

- **Season Explorer:** Explore season standings, weekly judges' scores, and contestant performance.
- **Professional Dancer Explorer:** Analyze professional dancers' careers, placements, and Mirrorball wins.
- **Celebrity Explorer:** Explore individual celebrity contestants and their competition history.
- **Head-to-Head:** Compare celebrity contestants or professional dancers.
- **Records and Statistics:** Explore historical records, scoring trends, and competition achievements.
- **Fan Voting Analysis:** Visualize estimated fan support, voting trends, uncertainty, and relationships between judges' scores and estimated fan support.

## Technologies

- Python
- Streamlit
- Pandas
- Plotly
- Terraform
- Microsoft Azure App Service
- AWS Elastic Beanstalk
- Google Cloud Run
- Docker
- Git and GitHub

## Running the Application Locally

Clone the repository:

```bash
git clone https://github.com/camsandwich-hi/dwts-dashboard.git
cd dwts-dashboard
```

Create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Start the Streamlit application:

```bash
python -m streamlit run app.py
```

## Cloud Infrastructure

Terraform was used to define infrastructure configurations for three major cloud providers. Azure was selected for the actual application deployment, while AWS and GCP configurations were written and validated as alternative deployment approaches.

| Feature | Azure | AWS | GCP |
|---|---|---|---|
| Hosting service | App Service | Elastic Beanstalk | Cloud Run |
| Compute | B1 Linux plan | EC2 t3.micro | Serverless container |
| Python version | 3.12 | 3.12 | 3.12 |
| Application port | 8000 | 8501 | 8080 |
| Packaging | ZIP | ZIP and Procfile | Docker |
| Terraform validation | Passed | Passed | Passed |
| Actual deployment | Successful | Not performed | Not performed |

## Microsoft Azure Deployment

The Azure Terraform configuration is located in the root directory of the repository.

The configuration provisions:

- An Azure Resource Group
- A Linux B1 App Service Plan
- A Linux Web App
- Python 3.12 runtime
- HTTPS access
- WebSocket support for Streamlit
- Oryx build automation for dependency installation

Development and production environments are supported through Terraform workspaces and separate environment variable files.

The final application was deployed to the production environment in France Central using an Azure for Students subscription.

### Infrastructure Deployment

Authenticate with Azure:

```bash
az login
```

Set the subscription ID as an environment variable:

```bash
export TF_VAR_subscription_id="$(az account show --query id -o tsv)"
```

Initialize and validate Terraform:

```bash
terraform init
terraform validate
```

Select the production workspace:

```bash
terraform workspace select prod
```

If the production workspace does not exist, create it first using `terraform workspace new prod`.

Generate and apply the deployment plan:

```bash
terraform plan -var-file="environments/prod.tfvars" -out=prod.tfplan
terraform apply "prod.tfplan"
```

### Application Deployment

Package the application files:

```bash
rm -f app.zip

zip -r app.zip \
  app.py \
  data_utils.py \
  navigation.py \
  requirements.txt \
  pages/ \
  data/ \
  .streamlit/config.toml \
  -x "*/__pycache__/*" "*.pyc" "*.DS_Store"
```

Deploy the application:

```bash
az webapp deploy \
  --resource-group rg-dwts-dashboard-prod \
  --name app-dwts-dashboard-prod \
  --src-path app.zip \
  --type zip \
  --async true
```

### Deployment Results and Troubleshooting

Terraform successfully created all three Azure resources.

The initial application deployment encountered an HTTP 504 Gateway Timeout. The website also temporarily returned an HTTP 503 Service Unavailable error.

After reviewing the Azure deployment logs, I determined that the deployment had been interrupted by an SCM container restart during the Oryx build process. The logs confirmed that Python detection, SDK installation, virtual environment creation, and dependency resolution had progressed successfully.

I verified the application settings and retried the deployment using asynchronous deployment after allowing the infrastructure additional time to initialize.

The second deployment completed successfully:

- Build successful
- Site started successfully
- Deployment status: 4
- Runtime status: RuntimeSuccessful
- Successful instances: 1
- Failed instances: 0

I then manually tested the live dashboard and confirmed that all six dashboard pages were working.

## Amazon Web Services (AWS)

The AWS Terraform configuration is located in `terraform/aws/`.

The proposed architecture uses AWS Elastic Beanstalk to manage a Python application running on a single EC2 instance.

The configuration defines:

- Elastic Beanstalk application
- Elastic Beanstalk environment
- IAM role and policy attachment
- EC2 instance profile
- Python platform selection
- Application environment variables
- Deployment outputs

A Procfile is included to define the Streamlit startup command.

### Validation

```bash
terraform -chdir=terraform/aws init
terraform -chdir=terraform/aws validate
```

Terraform successfully initialized and validated using AWS provider version 6.75.0.

### AWS Limitations

The AWS configuration was not deployed. An actual deployment would require AWS credentials, appropriate service permissions and networking, a supported Elastic Beanstalk platform, and uploading an application bundle containing the Procfile.

The proposed single-instance configuration does not include a load balancer or a custom HTTPS certificate. Streamlit WebSocket proxy behavior and runtime performance have not been tested.

## Google Cloud Platform (GCP)

The GCP Terraform configuration is located in `terraform/gcp/`.

The proposed architecture uses Google Cloud Run to host the Streamlit application inside a Docker container.

The configuration defines:

- Required Google Cloud APIs
- Artifact Registry Docker repository
- Cloud Run service
- CPU and memory allocation
- Automatic scaling from zero to two instances
- Public application access
- Deployment outputs

A Dockerfile and `.dockerignore` file are included in the root directory to support container-based application packaging.

### Validation

```bash
terraform -chdir=terraform/gcp init
terraform -chdir=terraform/gcp validate
```

Terraform successfully initialized and validated using Google provider version 7.46.2.

### GCP Limitations

The GCP configuration was not deployed. An actual deployment would require an authenticated Google Cloud project with billing enabled and appropriate permissions.

The Artifact Registry repository would need to be created before building and uploading the Docker image. The resulting image URI would then be supplied to Terraform before deploying Cloud Run.

Public access would depend on Google Cloud organization policies. The Docker image and Cloud Run runtime have not been tested.

## Data and Analytical Limitations

The dashboard uses the 2026 Mathematical Contest in Modeling Problem C dataset, supplemental Season 35 data, and an existing estimated fan voting dataset.

Fan voting estimates are not actual publicly released voting totals. They should be interpreted as estimates rather than verified measures of audience voting behavior.

Season 35 is included in the historical dashboard, but estimated fan voting results are not currently available for that season.

Additional research into developing an independent fan voting estimation model is ongoing and is not included in this deployment.

## AI Assistance and Learning Experience

I used ChatGPT throughout the development process to help understand cloud infrastructure concepts, write and review Terraform configurations, develop application features, and troubleshoot deployment issues.

AI assistance was particularly helpful when comparing equivalent services across Azure, AWS, and GCP and understanding how application packaging and deployment differ between cloud providers.

Rather than relying solely on generated code, I worked through the configurations step by step, reviewed the purpose of individual resources, executed Terraform commands, examined deployment logs, and manually tested the deployed application.

This project helped me better understand infrastructure as code, cloud provider differences, application deployment, dependency management, environment configuration, and troubleshooting.

## Resource Cleanup

Azure resources can be removed when they are no longer needed to avoid unnecessary charges and conserve student subscription credits.

```bash
terraform workspace select prod
terraform destroy -var-file="environments/prod.tfvars"
```

Destroying the infrastructure will make the live application unavailable until it is deployed again.

No AWS or GCP infrastructure was created for this assignment.