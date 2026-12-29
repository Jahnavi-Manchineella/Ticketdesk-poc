variable "project"                  { type = string }
variable "environment"              { type = string }
variable "aws_region"               { type = string }
variable "vpc_id"                   { type = string }
variable "public_subnet_ids"        { type = list(string) }
variable "private_subnet_ids"       { type = list(string) }
variable "alb_sg_id"                { type = string }
variable "ecs_sg_id"                { type = string }
variable "ecr_image_url"            { type = string }
variable "task_execution_role_arn"  { type = string }
variable "task_role_arn"            { type = string }
variable "db_secret_arn"            { type = string }
variable "db_host"                  { type = string }
variable "db_name"                  { type = string }
variable "s3_bucket_name"           { type = string }
variable "app_env"                  { type = string  default = "production" }
variable "container_port"           { type = number  default = 8000 }
variable "desired_count"            { type = number  default = 2 }
variable "cpu"                      { type = number  default = 512 }
variable "memory"                   { type = number  default = 1024 }
variable "log_retention_days"       { type = number  default = 30 }
