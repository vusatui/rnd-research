# ---------- identity, keys, secrets, observability, AI ----------
resource "aws_cognito_user_pool" "customers" {
  name = "parcelhub-customers"
}

resource "aws_iam_role" "eks" {
  name               = "parcelhub-eks"
  assume_role_policy = "{}"
}

resource "aws_iam_role" "lambda" {
  name               = "parcelhub-lambda"
  assume_role_policy = "{}"
}

resource "aws_iam_role" "sfn" {
  name               = "parcelhub-sfn"
  assume_role_policy = "{}"
}

resource "aws_iam_policy" "app" {
  name = "parcelhub-app"
  policy = jsonencode({
    Statement = [
      { Effect = "Allow", Action = ["s3:GetObject", "s3:PutObject"], Resource = "${aws_s3_bucket.photos.arn}/*" },
      { Effect = "Allow", Action = ["dynamodb:PutItem", "dynamodb:Query"], Resource = aws_dynamodb_table.tracking_events.arn },
      { Effect = "Allow", Action = ["sqs:SendMessage"], Resource = aws_sqs_queue.label_jobs.arn },
      { Effect = "Allow", Action = ["kms:Decrypt"], Resource = aws_kms_key.data.arn },
      { Effect = "Allow", Action = ["bedrock:InvokeModel"], Resource = "*" }
    ]
  })
}

resource "aws_kms_key" "data" {
  description = "parcelhub data key (AWS-generated key material)"
}

resource "aws_secretsmanager_secret" "db" {
  name = "parcelhub/db"
}

resource "aws_cloudwatch_log_group" "api" {
  name = "/parcelhub/api"
}

resource "aws_bedrock_guardrail" "claims" {
  name                      = "claims-guardrail"
  blocked_input_messaging   = "blocked"
  blocked_outputs_messaging = "blocked"
}
