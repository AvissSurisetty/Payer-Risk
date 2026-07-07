# 🏥 Payer Risk Intelligence Platform – Enterprise AI/ML Claims Risk Pipeline

Payer Risk Intelligence Platform is an enterprise AI/ML application that helps healthcare insurance companies automatically assess the fraud risk of incoming insurance claims using an end-to-end machine learning pipeline. The platform performs feature engineering, AI-based risk scoring, model governance, and Human-in-the-Loop (HITL) review before determining whether a claim should be automatically processed or routed to a human investigator.

Instead of relying solely on AI decisions, the platform combines AWS Step Functions, AWS Lambda, and enterprise governance rules to ensure every prediction is explainable, auditable, and compliant with healthcare insurance operations.

---

# Features

- End-to-end AI/ML claims risk pipeline
- Feature Engineering Pipeline
- AI Fraud Risk Scoring
- Explainable AI (XAI)
- Model Governance
- Human-in-the-Loop (HITL)
- AWS Step Functions workflow orchestration
- AWS Lambda serverless pipeline
- Amazon RDS PostgreSQL persistence
- Streamlit Operations Dashboard
- FastAPI REST APIs
- Amazon ECS Fargate deployment

---

# Tech Stack

## AI / Machine Learning

- Python
- Feature Engineering
- AI Risk Scoring
- Explainable AI (XAI)
- Model Governance
- Human-in-the-Loop (HITL)
- Enterprise AI Pipelines

---

## Backend

- FastAPI
- SQLAlchemy
- PostgreSQL
- Docker
- Boto3

---

## Frontend

- Streamlit

---

## AWS

- AWS Step Functions
- AWS Lambda
- Amazon ECS Fargate
- Amazon ECR
- Amazon RDS PostgreSQL
- Amazon CloudWatch
- Application Load Balancer (ALB)
- IAM
- Amazon VPC
- Security Groups

---

# Prerequisites

Before running the project, make sure you have:

- Python 3.11+
- Docker Desktop
- AWS Account
- AWS CLI configured
- Git

AWS resources required:

- Amazon ECS Cluster
- Amazon ECR Repository
- Amazon RDS PostgreSQL Instance
- AWS Step Functions
- AWS Lambda
- Application Load Balancer

---

# Clone Repository

```bash
git clone https://github.com/AvissSurisetty/Payer-Risk-Intelligence-Platform.git

cd Payer-Risk-Intelligence-Platform
```

---

# Step 1 - Configure Backend

Create a `.env` file.

```env
AWS_REGION=us-east-1

DATABASE_URL=postgresql://postgres:password@localhost:5432/payer_risk

USE_AWS_PIPELINE=false

STEP_FUNCTION_ARN=YOUR_STEP_FUNCTION_ARN
```

---

# Step 2 - Start PostgreSQL

Run PostgreSQL using Docker.

```bash
docker compose up postgres
```

or

Use an existing PostgreSQL database.

---

# Step 3 - Run Backend Locally

Install dependencies.

```bash
pip install -r requirements.txt
```

Run FastAPI.

```bash
uvicorn app.main:app --reload --port 8080
```

Swagger UI

```
http://localhost:8080/docs
```

---

# Step 4 - Submit Claims

Example request.

```json
{
  "claim_id":"CLM10001",
  "member_id":"MEM999",
  "provider_id":"PRV999",
  "diagnosis_code":"R52",
  "procedure_code":"72148",
  "billed_amount":18000,
  "place_of_service":"unknown"
}
```

The backend automatically:

- Creates engineered features
- Scores fraud risk
- Generates AI explanation
- Performs governance checks
- Creates Human Review case (if required)

---

# Step 5 - Configure AWS Pipeline

Create AWS resources:

- Step Functions
- Lambda Functions
- Amazon RDS PostgreSQL
- IAM Roles

Configure:

```env
USE_AWS_PIPELINE=true

STEP_FUNCTION_ARN=YOUR_STEP_FUNCTION_ARN
```

Now every submitted claim follows the AWS pipeline instead of local execution.

---

# Step 6 - Deploy Backend to Amazon ECS

Build Docker image.

```bash
docker build -f Dockerfile.backend -t payer-risk-backend .
```

Tag image.

```bash
docker tag payer-risk-backend:latest ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/payer-risk-backend:latest
```

Push image.

```bash
docker push ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/payer-risk-backend:latest
```

Create:

- Amazon ECS Task Definition
- ECS Service
- Application Load Balancer

Wait until one task is healthy.

Open Swagger.

```
http://YOUR_BACKEND_ALB/docs
```

---

# Step 7 - Deploy Streamlit Operations Center

Build Docker image.

```bash
docker build -f Dockerfile.streamlit -t payer-risk-streamlit .
```

Tag image.

```bash
docker tag payer-risk-streamlit:latest ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/payer-risk-streamlit:latest
```

Push image.

```bash
docker push ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/payer-risk-streamlit:latest
```

Create:

- ECS Task Definition
- ECS Service
- Application Load Balancer

Configure environment variable.

```env
BACKEND_URL=http://YOUR_BACKEND_ALB
```

Open.

```
http://YOUR_STREAMLIT_ALB
```

---

# Sample Claims

## Low Risk

```json
{
  "claim_id":"CLM20001",
  "member_id":"MEM001",
  "provider_id":"PRV001",
  "diagnosis_code":"J20",
  "procedure_code":"99213",
  "billed_amount":150,
  "place_of_service":"office"
}
```

---

## High Risk

```json
{
  "claim_id":"CLM20002",
  "member_id":"MEM999",
  "provider_id":"PRV999",
  "diagnosis_code":"R52",
  "procedure_code":"72148",
  "billed_amount":18000,
  "place_of_service":"unknown"
}
```

---

# AI/ML Pipeline

Every insurance claim follows the complete AI/ML pipeline.

```
Claim Submitted

        │

        ▼

Data Validation

        │

        ▼

Feature Engineering

        │

        ▼

AI Risk Scoring

        │

        ▼

Model Governance

        │

        ▼

Explainable AI

        │

        ▼

Human Review Decision

        │

 ┌──────┴──────┐

 ▼             ▼

Auto Clear   Investigator Review

        │

        ▼

Persist Results (Amazon RDS)
```

---

# AWS Architecture

```
                    Internet

                        │

        Application Load Balancer

                        │

              Amazon ECS Fargate

               (FastAPI Backend)

                        │

              AWS Step Functions

                        │

 ┌────────────┬────────────┬────────────┐

 │            │            │

Normalize  Feature Eng.  AI Scoring

 Lambda      Lambda       Lambda

 │            │            │

 └────────────┴────────────┘

               │

      Model Governance Lambda

               │

     AI Explanation Lambda

               │

 Persist Results Lambda

               │

      Amazon RDS PostgreSQL

               │

 Streamlit Operations Center
```

---

# Human-in-the-Loop Workflow

Every claim follows this workflow.

```
Insurance Claim

        │

        ▼

AI/ML Pipeline

        │

        ▼

Risk Prediction

        │

        ▼

Governance Validation

        │

 ┌──────┴─────────┐

 ▼                ▼

Low Risk      High Risk

 ▼                ▼

Auto Clear   Human Review

        │

        ▼

Final Decision

        │

        ▼

Audit Log
```

---

# Future Improvements

- Amazon SageMaker model deployment
- Real-time feature store
- Feature drift monitoring
- CloudWatch dashboards
- EventBridge notifications
- Amazon SNS alerts
- Secrets Manager integration
- CI/CD using GitHub Actions
- Terraform / CloudFormation
- Kubernetes deployment
- Model observability
- Multi-region deployment

---

# Disclaimer

This project uses synthetic healthcare insurance claims and provider/member data for demonstration purposes only. It showcases enterprise AI/ML pipelines, feature engineering, explainable AI, model governance, Human-in-the-Loop workflows, AWS Step Functions orchestration, and cloud-native deployment. It is not intended for production healthcare or insurance decision-making.

---

# Author

**Gnana Aviss Surisetty**

AI Engineer | AI/ML Engineer | Python | FastAPI | AWS | Machine Learning | AI Pipelines | Step Functions | Human-in-the-Loop | Feature Engineering

GitHub:
https://github.com/AvissSurisetty
