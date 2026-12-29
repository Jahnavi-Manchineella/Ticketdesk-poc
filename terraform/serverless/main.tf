###############################################################################
# Module: serverless
# Creates: Lambda function + S3 event trigger for thumbnail generation
# Safety: Lambda writes to thumbnails/ and cannot read thumbnails/ — prevents
#         self-triggering loops.
###############################################################################

locals {
  function_name = "${var.project}-${var.environment}-thumbnail"
  lambda_zip    = "${path.module}/thumbnail.zip"
}

data "archive_file" "lambda" {
  type        = "zip"
  source_dir  = "${path.root}/../lambda/thumbnail"
  output_path = local.lambda_zip
}

resource "aws_lambda_function" "thumbnail" {
  function_name    = local.function_name
  role             = var.lambda_role_arn
  handler          = "handler.lambda_handler"
  runtime          = "python3.12"
  filename         = local.lambda_zip
  source_code_hash = data.archive_file.lambda.output_base64sha256
  timeout          = 30
  memory_size      = 512

  environment {
    variables = {
      S3_BUCKET_NAME   = var.attachments_bucket
      UPLOAD_PREFIX    = var.upload_prefix
      THUMBNAIL_PREFIX = var.thumbnail_prefix
    }
  }

  tags = { Name = local.function_name }
}

resource "aws_cloudwatch_log_group" "lambda" {
  name              = "/aws/lambda/${local.function_name}"
  retention_in_days = 30
}

# S3 permission to invoke Lambda
resource "aws_lambda_permission" "s3" {
  statement_id  = "AllowS3Invoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.thumbnail.function_name
  principal     = "s3.amazonaws.com"
  source_arn    = "arn:aws:s3:::${var.attachments_bucket}"
}

# S3 event notification – only for uploads/ prefix
resource "aws_s3_bucket_notification" "uploads" {
  bucket = var.attachments_bucket

  lambda_function {
    lambda_function_arn = aws_lambda_function.thumbnail.arn
    events              = ["s3:ObjectCreated:*"]
    filter_prefix       = var.upload_prefix

    # Safety: thumbnails/ prefix is explicitly excluded by using
    # filter_prefix = uploads/ — objects in thumbnails/ never trigger this.
  }

  depends_on = [aws_lambda_permission.s3]
}
