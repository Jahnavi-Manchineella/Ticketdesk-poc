# Evidence Register

Record screenshots and command outputs here **only after you have actually run them**.
Do not fabricate evidence.

## What to capture per milestone

### M0 – Manual console deployment
- [ ] ECS cluster created (screenshot)
- [ ] Task definition JSON
- [ ] ALB listener and target group (screenshot)
- [ ] `curl http://ALB-DNS/health` output

### M1 – Container
- [ ] `docker build` output showing multi-stage layers
- [ ] `docker inspect IMAGE | grep User` showing non-root UID
- [ ] `docker run` and `curl localhost:8000/health` output
- [ ] ECR push with SHA tag (screenshot from ECR console)
- [ ] ECR scan findings (screenshot)

### M2 – Terraform networking
- [ ] `terraform plan` output (resource count)
- [ ] `terraform apply` completion
- [ ] VPC and subnet diagram (screenshot from VPC console)
- [ ] `aws ec2 describe-vpcs` output

### M3 – Database and secrets
- [ ] RDS instance created (screenshot)
- [ ] `aws secretsmanager describe-secret` output
- [ ] Ticket created, ECS task restarted, ticket fetched again (curl output)
- [ ] `git-secrets --scan` or Gitleaks output showing 0 findings

### M4 – Frontend
- [ ] S3 bucket with private ACL (screenshot)
- [ ] CloudFront distribution (screenshot)
- [ ] Browser accessing `/` via CloudFront domain
- [ ] `/api/v1/tickets` returning JSON via CloudFront `/api/*` route

### M5 – Attachments and Lambda
- [ ] Presigned URL returned by API
- [ ] `curl -X PUT` directly to S3 (bypassing API)
- [ ] Thumbnail appearing in `thumbnails/` prefix
- [ ] Lambda execution log in CloudWatch

### M6 – Pipeline
- [ ] GitHub Actions workflow run (screenshot)
- [ ] Broken test blocking deployment (screenshot)
- [ ] Fixed test allowing deployment (screenshot)

### M7 – Observability
- [ ] CloudWatch dashboard (screenshot)
- [ ] All 3 alarms in ALARM state (screenshot)
- [ ] SNS email notification received (screenshot)

### M8 – Hardening
- [ ] Gitleaks scan output
- [ ] IAM policy review – no `Action: *` on `Resource: *`
- [ ] RDS security group showing no 0.0.0.0/0 inbound
- [ ] Load test report (Locust HTML)
- [ ] Cost Explorer screenshot
- [ ] `terraform destroy` output

---

## Recorded Evidence

_Add entries here as you complete each milestone._
