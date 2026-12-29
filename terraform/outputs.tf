output "alb_dns_name" {
  description = "Public DNS name of the Application Load Balancer"
  value       = module.ecs.alb_dns_name
}

output "cloudfront_domain" {
  description = "CloudFront distribution domain name"
  value       = module.frontend.cloudfront_domain
}

output "ecr_repository_url" {
  description = "ECR repository URL for docker push"
  value       = module.ecr.repository_url
}

output "db_host" {
  description = "RDS endpoint hostname"
  value       = module.database.db_host
  sensitive   = true
}

output "attachments_bucket_name" {
  description = "S3 bucket for ticket attachments"
  value       = module.frontend.attachments_bucket_name
}
