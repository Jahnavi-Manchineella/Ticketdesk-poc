variable "project"            { type = string }
variable "environment"        { type = string }
variable "aws_region"         { type = string }
variable "alb_arn_suffix"     { type = string }
variable "tg_arn_suffix"      { type = string }
variable "ecs_cluster_name"   { type = string }
variable "ecs_service_name"   { type = string }
variable "db_identifier"      { type = string }
variable "alarm_email"        { type = string }
variable "log_retention_days" { type = number  default = 30 }
