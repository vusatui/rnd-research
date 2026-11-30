"""Photo storage. Uses only the S3 API, and the endpoint comes from config: this file survives an exit unchanged."""
import os

import boto3

s3 = boto3.client("s3", endpoint_url=os.environ.get("S3_ENDPOINT"))  # None -> AWS; any S3-compatible URL otherwise
BUCKET = os.environ.get("PHOTO_BUCKET", "parcelhub-photos")


def save_photo(parcel_id: str, data: bytes) -> str:
    key = f"photos/{parcel_id}.jpg"
    s3.put_object(Bucket=BUCKET, Key=key, Body=data, ContentType="image/jpeg")
    return key
