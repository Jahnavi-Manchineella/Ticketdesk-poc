###############################################################################
# Module: database
# Creates: RDS PostgreSQL (private), Secrets Manager secret, Parameter Store
###############################################################################

resource "random_password" "db" {
  length           = 24
  special          = true
  override_special = "!#$%&*()-_=+[]{}<>:?"
}

# ── Secrets Manager ───────────────────────────────────────────────────────────

resource "aws_secretsmanager_secret" "db" {
  name                    = "${var.project}/${var.environment}/db-credentials"
  description             = "RDS master credentials for TicketDesk"
  recovery_window_in_days = 7   # Allows recovery; set to 0 for instant delete in dev

  tags = { Name = "${var.project}-${var.environment}-db-secret" }
}

resource "aws_secretsmanager_secret_version" "db" {
  secret_id = aws_secretsmanager_secret.db.id
  secret_string = jsonencode({
    username = var.db_username
    password = random_password.db.result
    host     = aws_db_instance.main.address
    port     = 5432
    dbname   = var.db_name
    url      = "postgresql+asyncpg://${var.db_username}:${random_password.db.result}@${aws_db_instance.main.address}:5432/${var.db_name}"
  })

  depends_on = [aws_db_instance.main]
}

# ── Parameter Store ───────────────────────────────────────────────────────────

resource "aws_ssm_parameter" "app_env" {
  name  = "/${var.project}/${var.environment}/APP_ENV"
  type  = "String"
  value = var.environment
}

resource "aws_ssm_parameter" "s3_bucket" {
  name  = "/${var.project}/${var.environment}/S3_BUCKET_NAME"
  type  = "String"
  value = var.s3_bucket_name
}

resource "aws_ssm_parameter" "aws_region" {
  name  = "/${var.project}/${var.environment}/AWS_REGION"
  type  = "String"
  value = var.aws_region
}

# ── RDS Subnet Group ──────────────────────────────────────────────────────────

resource "aws_db_subnet_group" "main" {
  name       = "${var.project}-${var.environment}-db-subnet-group"
  subnet_ids = var.private_subnet_ids

  tags = { Name = "${var.project}-${var.environment}-db-subnet-group" }
}

# ── RDS Instance ──────────────────────────────────────────────────────────────

resource "aws_db_instance" "main" {
  identifier = "${var.project}-${var.environment}-db"

  engine         = var.db_engine
  engine_version = var.db_engine_version
  instance_class = var.db_instance_class

  db_name  = var.db_name
  username = var.db_username
  password = random_password.db.result

  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [var.db_sg_id]

  # Security: never expose to the internet
  publicly_accessible = false

  # Storage
  allocated_storage     = 20
  max_allocated_storage = 100
  storage_type          = "gp3"
  storage_encrypted     = true

  # Backup and maintenance
  backup_retention_period = 7
  backup_window           = "02:00-03:00"
  maintenance_window      = "sun:04:00-sun:05:00"
  deletion_protection     = false   # Set true in prod

  # On destroy – take a final snapshot
  final_snapshot_identifier = "${var.project}-${var.environment}-final-snapshot"
  skip_final_snapshot       = false

  # Performance Insights (free tier)
  performance_insights_enabled = true

  tags = { Name = "${var.project}-${var.environment}-rds" }
}
