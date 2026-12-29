output "cloudfront_domain"        { value = aws_cloudfront_distribution.main.domain_name }
output "frontend_bucket_name"     { value = aws_s3_bucket.frontend.bucket }
output "attachments_bucket_name"  { value = aws_s3_bucket.attachments.bucket }
output "attachments_bucket_arn"   { value = aws_s3_bucket.attachments.arn }
