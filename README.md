# Project TicketDesk

## AWS Cloud Deployment POC

TicketDesk is an IT support ticket management application deployed on AWS using
Terraform, Docker, ECS Fargate, RDS PostgreSQL and GitHub Actions CI/CD.

## Technology Stack

| Layer | Technology |
|---|---|
| Backend API | Python FastAPI |
| Database | PostgreSQL (Amazon RDS) |
| Container | Docker (multi-stage, non-root) |
| Image Registry | Amazon ECR |
| Compute | Amazon ECS Fargate |
| Load Balancer | Application Load Balancer |
| Frontend | Static HTML/JS on S3 + CloudFront |
| File Storage | Amazon S3 (presigned uploads) |
| Thumbnails | AWS Lambda |
| Secrets | AWS Secrets Manager |
| Config | AWS Systems Manager Parameter Store |
| IaC | Terraform |
| CI/CD | GitHub Actions (OIDC, no stored keys) |
| Monitoring | Amazon CloudWatch |

## Team

| Member | Stream | Branch | Responsibility |
|---|---|---|---|
| A | Java / DevOps | feature/member-a | Docker, Terraform networking, ECS, ECR |
| B | .NET / Security | feature/member-b | Database, IAM, Secrets Manager, Parameter Store |
| C | Python / Frontend | feature/member-c | FastAPI, frontend, S3, Lambda |
| D | Testing / CI/CD | feature/member-d | Tests, GitHub Actions, monitoring |

## Repository Structure

```
ticketdesk-poc/
├── backend/          # FastAPI application (Member C)
├── frontend/         # Static frontend (Member C)
├── lambda/           # Thumbnail Lambda (Member C)
├── terraform/        # All IaC modules
│   ├── network/      # VPC, subnets, SGs (Member A)
│   ├── ecr/          # ECR repository (Member A)
│   ├── ecs/          # ECS cluster + service (Member A)
│   ├── database/     # RDS PostgreSQL (Member B)
│   ├── security/     # IAM roles and policies (Member B)
│   ├── frontend/     # S3 + CloudFront (Member C)
│   ├── serverless/   # Lambda + S3 attachments (Member C)
│   └── monitoring/   # CloudWatch logs/alarms (Member D)
├── tests/            # Automated tests (Member D)
│   ├── unit/
│   ├── integration/
│   ├── smoke/
│   └── load/
├── .github/
│   └── workflows/    # CI/CD pipelines (Member D)
└── docs/             # Architecture, evidence, problems
```

## Quick Start (local development)

```bash
# 1. Clone
git clone https://github.com/YOUR-ORG/ticketdesk-poc.git
cd ticketdesk-poc

# 2. Copy env template
cp backend/.env.example backend/.env
# Edit backend/.env with your local DB credentials

# 3. Start with Docker Compose
docker compose up --build

# 4. Verify health
curl http://localhost:8000/health

# 5. Open API docs
open http://localhost:8000/docs
```

## AWS Deployment

See [docs/deployment.md](docs/deployment.md) for the full deployment guide.

## Security Pass/Fail Rules

- No credentials, keys or passwords in the repo, code, tfvars or logs.
- No IAM policy with `Action: "*"` on `Resource: "*"`.
- Database never reachable from the internet.
- Stack rebuilds from zero with documented commands.
- `terraform destroy` leaves nothing billable behind.

## Project Status

Implementation in progress. Deadline: 4 January 2027.
