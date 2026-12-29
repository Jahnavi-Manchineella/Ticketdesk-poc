variable "project"            { type = string }
variable "environment"        { type = string }
variable "vpc_id"             { type = string }
variable "private_subnet_ids" { type = list(string) }
variable "db_sg_id"           { type = string }
variable "db_name"            { type = string }
variable "db_username"        { type = string }
variable "db_instance_class"  { type = string }
variable "db_engine"          { type = string }
variable "db_engine_version"  { type = string }
variable "aws_region"         { type = string  default = "ap-south-1" }
variable "s3_bucket_name"     { type = string  default = "" }
