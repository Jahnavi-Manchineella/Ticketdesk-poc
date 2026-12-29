# Individual Contribution Register

Update this file after every milestone. Only record work that appears in Git
history or has been confirmed by the team lead.

## Format

| Emp Name | Role | Evaluation Area | Module / Files | Contribution |
|---|---|---|---|---|

---

## Member A – Java / DevOps Lead

| Emp Name | Role | Evaluation Area | Module / Files | Contribution |
|---|---|---|---|---|
| Member A | DevOps | Container | Dockerfile, .dockerignore | Multi-stage non-root Docker image |
| Member A | DevOps | Infrastructure | terraform/network/ | VPC, subnets, IGW, NAT, route tables |
| Member A | DevOps | Infrastructure | terraform/ecr/ | ECR repository with scan on push |
| Member A | DevOps | Compute | terraform/ecs/ | ECS cluster, task definition, ALB, service |
| Member A | DevOps | State | terraform/bootstrap/ | Remote S3 state backend |

---

## Member B – .NET / Security and Database Lead

| Emp Name | Role | Evaluation Area | Module / Files | Contribution |
|---|---|---|---|---|
| Member B | Security | IAM | terraform/security/ | Execution, task, Lambda and pipeline roles |
| Member B | Database | RDS | terraform/database/ | RDS PostgreSQL, subnet group, encryption |
| Member B | Secrets | Secrets Manager | terraform/database/ | DB credentials in Secrets Manager |
| Member B | Config | Parameter Store | terraform/database/ | App config in Parameter Store |

---

## Member C – Python / Frontend Lead

| Emp Name | Role | Evaluation Area | Module / Files | Contribution |
|---|---|---|---|---|
| Member C | Backend | FastAPI | backend/ | Ticket CRUD, comments, attachments API |
| Member C | Backend | Migrations | backend/alembic/ | Alembic schema migrations |
| Member C | Frontend | Static site | frontend/ | HTML/CSS/JS single-page application |
| Member C | Storage | S3 | backend/app/s3.py | Presigned PUT URL generation |
| Member C | Serverless | Lambda | lambda/thumbnail/ | Thumbnail generator |
| Member C | Infrastructure | CloudFront | terraform/frontend/ | S3 + CloudFront distribution |
| Member C | Infrastructure | Serverless | terraform/serverless/ | Lambda + S3 event trigger |

---

## Member D – Testing / CI/CD and Observability Lead

| Emp Name | Role | Evaluation Area | Module / Files | Contribution |
|---|---|---|---|---|
| Member D | Testing | Unit tests | tests/unit/ | Schema, config and health endpoint tests |
| Member D | Testing | Integration tests | tests/integration/ | Tickets and comments API integration tests |
| Member D | Testing | Smoke tests | tests/smoke/ | Live deployment smoke tests |
| Member D | Testing | Load tests | tests/load/ | Locust 20-user 5-minute load test |
| Member D | CI/CD | Pipeline | .github/workflows/ | Build, test, scan, push, deploy, smoke |
| Member D | Monitoring | CloudWatch | terraform/monitoring/ | Log groups, dashboard, 3 alarms |
| Member D | Documentation | Docs | docs/ | Evidence register, problems log |
