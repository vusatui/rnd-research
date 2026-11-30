# ---------- data ----------
resource "aws_db_instance" "orders" {
  identifier        = "parcelhub-orders"
  engine            = "postgres"
  engine_version    = "17"
  instance_class    = "db.r7g.large"
  allocated_storage = 400
  storage_encrypted = true
  kms_key_id        = aws_kms_key.data.arn
}

resource "aws_s3_bucket" "photos" {
  bucket = "parcelhub-photos"
}

resource "aws_s3_bucket_versioning" "photos" {
  bucket = aws_s3_bucket.photos.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_object_lock_configuration" "photos" {
  bucket = aws_s3_bucket.photos.id
  rule {
    default_retention {
      mode = "COMPLIANCE"
      days = 365
    }
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "photos" {
  bucket = aws_s3_bucket.photos.id
  rule {
    id     = "to-glacier"
    status = "Enabled"
    transition {
      days          = 90
      storage_class = "GLACIER"
    }
  }
}

resource "aws_s3_bucket" "web" {
  bucket = "parcelhub-web"
}

resource "aws_dynamodb_table" "tracking_events" {
  name         = "tracking-events"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "parcel_id"
  range_key    = "ts"
  stream_enabled   = true
  stream_view_type = "NEW_IMAGE"
  attribute {
    name = "parcel_id"
    type = "S"
  }
  attribute {
    name = "ts"
    type = "N"
  }
}

resource "aws_elasticache_replication_group" "sessions" {
  replication_group_id = "parcelhub-sessions"
  description          = "session cache"
  engine               = "valkey"
  node_type            = "cache.t4g.small"
}

resource "aws_msk_cluster" "events" {
  cluster_name           = "parcelhub-events"
  kafka_version          = "3.9.x"
  number_of_broker_nodes = 3
}
