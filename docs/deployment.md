# Deployment Guide

## Prerequisites

| Tool | Version | Purpose |
|---|---|---|
| AWS CLI | v2 | Authenticate and push ECR |
| Docker | 24+ | Build container image |
| Terraform | 1.7+ | Provision infrastructure |
| Git | any | Tag commits for image SHA |

---

## Step 0 – AWS authentication

```bash
aws configure sso --profile ticketdesk
aws sso login --profile ticketdesk
aws sts get-caller-identity --profile ticketdesk
```

---

## Step 1 – Bootstrap remote state (run once)

```bash
cd terraform/bootstrap
terraform init
terraform apply
# Note the state_bucket_name from the output
```

Update `terraform/main.tf` backend block with the printed bucket name.

---

## Step 2 – Fill in tfvars

```bash
cp terraform/terraform.tfvars.example terraform/terraform.tfvars
# Edit terraform/terraform.tfvars with your values
```

---

## Step 3 – Initialize and plan

```bash
cd terraform
terraform init
terraform plan -out=tfplan
# Review the plan carefully before applying
```

---

## Step 4 – Apply (network + ECR first)

```bash
terraform apply tfplan
```

Note the outputs:
- `ecr_repository_url`
- `alb_dns_name`
- `cloudfront_domain`

---

## Step 5 – Build and push the Docker image

```bash
# From the repo root
GIT_SHA=$(git rev-parse --short HEAD)
ECR_URL=$(terraform -chdir=terraform output -raw ecr_repository_url)

aws ecr get-login-password --profile ticketdesk | \
  docker login --username AWS --password-stdin "${ECR_URL%/*}"

docker build -t "${ECR_URL}:sha-${GIT_SHA}" -t "${ECR_URL}:latest" .
docker push "${ECR_URL}:sha-${GIT_SHA}"
docker push "${ECR_URL}:latest"
```

---

## Step 6 – Upload frontend to S3

```bash
FRONTEND_BUCKET=$(terraform -chdir=terraform output -raw frontend_bucket_name 2>/dev/null || \
  terraform -chdir=terraform output -raw attachments_bucket_name)
CF_DOMAIN=$(terraform -chdir=terraform output -raw cloudfront_domain)

# Inject the API base URL into the frontend
sed "s|/api/v1|https://${CF_DOMAIN}/api/v1|g" \
  frontend/index.html > /tmp/index.html

aws s3 cp /tmp/index.html   s3://${FRONTEND_BUCKET}/index.html
aws s3 cp frontend/styles.css s3://${FRONTEND_BUCKET}/styles.css
```

---

## Step 7 – Verify deployment

```bash
ALB=$(terraform -chdir=terraform output -raw alb_dns_name)

# Health check
curl -f "http://${ALB}/health"

# Smoke tests
SMOKE_BASE_URL="http://${ALB}" pytest tests/smoke/ -v
```

---

## Step 8 – Confirm a ticket survives an ECS restart

```bash
# 1. Create a ticket
curl -s -X POST "http://${ALB}/api/v1/tickets" \
  -H "Content-Type: application/json" \
  -d '{"title":"Persistence test","description":"survives restart","created_by":"tester"}' \
  | tee /tmp/ticket.json

TICKET_ID=$(cat /tmp/ticket.json | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")

# 2. Force a new deployment (ECS replaces all tasks)
aws ecs update-service \
  --cluster ticketdesk-dev-cluster \
  --service ticketdesk-dev-service \
  --force-new-deployment \
  --profile ticketdesk

# 3. Wait for stability
aws ecs wait services-stable \
  --cluster ticketdesk-dev-cluster \
  --services ticketdesk-dev-service \
  --profile ticketdesk

# 4. Ticket must still exist
curl -f "http://${ALB}/api/v1/tickets/${TICKET_ID}"
echo "PASS: ticket survived restart"
```

---

## Destroy and rebuild from zero

```bash
# 1. Empty S3 buckets first (Terraform cannot delete non-empty buckets)
aws s3 rm s3://BUCKET_NAME --recursive

# 2. Destroy (saves final RDS snapshot)
cd terraform
terraform destroy

# 3. Wait out the secret recovery window (7 days) OR force-delete:
aws secretsmanager delete-secret \
  --secret-id ticketdesk/dev/db-credentials \
  --force-delete-without-recovery

# 4. Rebuild from scratch
terraform apply
# Then repeat Steps 5–7 above
```

---

## Trigger each alarm safely

### Alarm 1 – ALB 5xx
```bash
# Stop the ECS service temporarily (causes unhealthy + 5xx)
aws ecs update-service \
  --cluster ticketdesk-dev-cluster \
  --service ticketdesk-dev-service \
  --desired-count 0
# Wait ~2 minutes, then restore
aws ecs update-service \
  --cluster ticketdesk-dev-cluster \
  --service ticketdesk-dev-service \
  --desired-count 2
```

### Alarm 2 – Unhealthy targets
```bash
# Same as above – setting desired-count to 0 removes all healthy targets
```

### Alarm 3 – RDS high CPU
```bash
# Connect via ECS exec or bastion and run a heavy query
# Example (run from an ECS task):
psql $DATABASE_URL -c "SELECT pg_sleep(60), md5(random()::text) FROM generate_series(1,100000);"
```
