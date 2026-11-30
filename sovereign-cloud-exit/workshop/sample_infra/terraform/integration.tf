# ---------- integration, functions, workflow ----------
resource "aws_sqs_queue" "label_jobs" {
  name = "label-jobs"
}

resource "aws_sns_topic" "delivery_updates" {
  name = "delivery-updates"
}

resource "aws_lambda_function" "on_tracking_event" {
  function_name = "on-tracking-event"
  runtime       = "python3.13"
  handler       = "handler.main"
  role          = aws_iam_role.lambda.arn
  filename      = "build/on_tracking_event.zip"
}

resource "aws_lambda_event_source_mapping" "tracking_stream" {
  event_source_arn = aws_dynamodb_table.tracking_events.stream_arn
  function_name    = aws_lambda_function.on_tracking_event.arn
  starting_position = "LATEST"
}

resource "aws_sfn_state_machine" "claims" {
  name     = "damage-claims"
  role_arn = aws_iam_role.sfn.arn
  definition = jsonencode({
    StartAt = "Classify"
    States = {
      Classify = { Type = "Task", Resource = aws_lambda_function.on_tracking_event.arn, End = true }
    }
  })
}

resource "aws_api_gateway_rest_api" "partner" {
  name = "partner-api"
}

resource "aws_cloudwatch_event_rule" "nightly" {
  name                = "nightly-report"
  schedule_expression = "cron(0 2 * * ? *)"
}
