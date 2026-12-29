variable "project"            { type = string }
variable "environment"        { type = string }
variable "vpc_id"             { type = string }
variable "s3_bucket_arn"      { type = string }
variable "secret_arn"         { type = string }
variable "param_arn"          { type = string }
variable "github_org"         { type = string  default = "YOUR-ORG" }
variable "github_repo"        { type = string  default = "ticketdesk-poc" }
variable "create_github_oidc" { type = bool    default = true }
