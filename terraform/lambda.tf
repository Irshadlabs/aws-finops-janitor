data "archive_file" "lambda_zip" {
  type        = "zip"
  source_dir  = "${path.module}/../src"
  output_path = "${path.module}/outputs/lambda_function.zip"
}

resource "aws_lambda_function" "ebs_janitor" {
  filename         = data.archive_file.lambda_zip.output_path
  function_name    = "aws-finops-ebs-janitor"
  role             = aws_iam_role.lambda_role.arn
  handler          = "ebs_janitor.lambda_handler"
  runtime          = "python3.12"
  timeout          = 60
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256

  environment {
    variables = {
      SLACK_WEBHOOK_URL = var.slack_webhook_url
    }
  }
}
