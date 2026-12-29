###############################################################################
# TicketDesk – Root Terraform configuration
# Calls all child modules in dependency order.
###############################################################################

terraform {
  required_version = ">= 1.7.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.40"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }

  # Remote state – bucket and table created by bootstrap/main.tf
  backend "s3" {
    bucket         = "tkt-tfstate-REPLACE_WITH_ACCOUNT_ID"
    key            = "ticketdesk/terraform.tfstate"
    region         = "ap-south-1"
    encrypt        = true
    dynamodb_table = "tkt-tfstate-lock"
  }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "TicketDesk"
      Owner       = var.owner
      Environment = var.environment
      CostCenter  = var.cost_center
    }
  }
}

###############################################################################
# Modules
###############################################################################

module "network" {
  source      = "./network"
  project     = var.project
  environment = var.environment
  aws_region  = var.aws_region
  vpc_cidr    = var.vpc_cidr
  az_count    = var.az_count
}

module "ecr" {
  source      = "./ecr"
  project     = var.project
  environment = var.environment
}

module "security" {
  source         = "./security"
  project        = var.project
  environment    = var.environment
  vpc_id         = module.network.vpc_id
  s3_bucket_arn  = module.frontend.attachments_bucket_arn
  secret_arn     = module.database.db_secret_arn
  param_arn      = "arn:aws:ssm:${var.aws_region}:${data.aws_caller_identity.current.account_id}:parameter/${var.project}/*"
}

module "database" {
  source              = "./database"
  project             = var.project
  environment         = var.environment
  vpc_id              = module.network.vpc_id
  private_subnet_ids  = module.network.private_subnet_ids
  db_sg_id            = module.security.db_sg_id
  db_name             = var.db_name
  db_username         = var.db_username
  db_instance_class   = var.db_instance_class
  db_engine           = var.db_engine
  db_engine_version   = var.db_engine_version
}

module "ecs" {
  source                  = "./ecs"
  project                 = var.project
  environment             = var.environment
  aws_region              = var.aws_region
  vpc_id                  = module.network.vpc_id
  public_subnet_ids       = module.network.public_subnet_ids
  private_subnet_ids      = module.network.private_subnet_ids
  alb_sg_id               = module.security.alb_sg_id
  ecs_sg_id               = module.security.ecs_sg_id
  ecr_image_url           = "${module.ecr.repository_url}:latest"
  task_execution_role_arn = module.security.ecs_execution_role_arn
  task_role_arn           = module.security.ecs_task_role_arn
  db_secret_arn           = module.database.db_secret_arn
  db_host                 = module.database.db_host
  db_name                 = var.db_name
  s3_bucket_name          = module.frontend.attachments_bucket_name
  app_env                 = var.environment
  container_port          = 8000
  desired_count           = var.ecs_desired_count
  cpu                     = var.ecs_cpu
  memory                  = var.ecs_memory
}

module "frontend" {
  source      = "./frontend"
  project     = var.project
  environment = var.environment
  alb_dns     = module.ecs.alb_dns_name
}

module "serverless" {
  source               = "./serverless"
  project              = var.project
  environment          = var.environment
  attachments_bucket   = module.frontend.attachments_bucket_name
  lambda_role_arn      = module.security.lambda_role_arn
  upload_prefix        = "uploads/"
  thumbnail_prefix     = "thumbnails/"
}

module "monitoring" {
  source              = "./monitoring"
  project             = var.project
  environment         = var.environment
  aws_region          = var.aws_region
  alb_arn_suffix      = module.ecs.alb_arn_suffix
  tg_arn_suffix       = module.ecs.target_group_arn_suffix
  ecs_cluster_name    = module.ecs.cluster_name
  ecs_service_name    = module.ecs.service_name
  db_identifier       = module.database.db_identifier
  alarm_email         = var.alarm_email
  log_retention_days  = var.log_retention_days
}

data "aws_caller_identity" "current" {}
