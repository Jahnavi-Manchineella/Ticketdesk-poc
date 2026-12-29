output "alb_sg_id"               { value = aws_security_group.alb.id }
output "ecs_sg_id"               { value = aws_security_group.ecs.id }
output "db_sg_id"                { value = aws_security_group.db.id }
output "ecs_execution_role_arn"  { value = aws_iam_role.ecs_execution.arn }
output "ecs_task_role_arn"       { value = aws_iam_role.ecs_task.arn }
output "lambda_role_arn"         { value = aws_iam_role.lambda.arn }
output "pipeline_role_arn"       { value = aws_iam_role.pipeline.arn }
