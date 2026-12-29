output "sns_topic_arn"       { value = aws_sns_topic.alarms.arn }
output "dashboard_name"      { value = aws_cloudwatch_dashboard.main.dashboard_name }
output "alarm_5xx_arn"       { value = aws_cloudwatch_metric_alarm.alb_5xx.arn }
output "alarm_unhealthy_arn" { value = aws_cloudwatch_metric_alarm.unhealthy_targets.arn }
output "alarm_rds_cpu_arn"   { value = aws_cloudwatch_metric_alarm.rds_cpu.arn }
