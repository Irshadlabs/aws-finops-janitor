resource "aws_cloudwatch_event_rule" "cron_schedule" {
  name                = "finops-janitor-daily-schedule"
  description         = "Triggers EBS Janitor Lambda daily"
  schedule_expression = "cron(0 10 * * ? *)"
}

resource "aws_cloudwatch_event_target" "trigger_lambda" {
  rule      = aws_cloudwatch_event_rule.cron_schedule.name
  target_id = "TriggerEBSJanitor"
  arn       = aws_lambda_function.ebs_janitor.arn
}

resource "aws_lambda_permission" "allow_cloudwatch" {
  statement_id  = "AllowExecutionFromCloudWatch"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.ebs_janitor.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.cron_schedule.arn
}
