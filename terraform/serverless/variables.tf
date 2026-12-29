variable "project"             { type = string }
variable "environment"         { type = string }
variable "attachments_bucket"  { type = string }
variable "lambda_role_arn"     { type = string }
variable "upload_prefix"       { type = string  default = "uploads/" }
variable "thumbnail_prefix"    { type = string  default = "thumbnails/" }
