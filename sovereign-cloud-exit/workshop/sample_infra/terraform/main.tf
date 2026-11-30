terraform {
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.0" }
  }
}

provider "aws" {
  region = "eu-central-1"
}

# ---------- network & compute ----------
resource "aws_vpc" "main" {
  cidr_block = "10.40.0.0/16"
}

resource "aws_eks_cluster" "core" {
  name     = "parcelhub-core"
  role_arn = aws_iam_role.eks.arn
  vpc_config { subnet_ids = ["subnet-a", "subnet-b"] }
}

resource "aws_ecr_repository" "api" {
  name = "parcelhub/api"
}

resource "aws_lb" "public" {
  name               = "parcelhub-public"
  load_balancer_type = "application"
}

resource "aws_cloudfront_distribution" "web" {
  enabled = true
  origin {
    domain_name = aws_s3_bucket.web.bucket_regional_domain_name
    origin_id   = "web"
  }
}

resource "aws_route53_zone" "public" {
  name = "parcelhub.example"
}
