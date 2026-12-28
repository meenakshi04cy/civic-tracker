import os
from pathlib import Path

import boto3
from botocore.config import Config

BUCKET = os.environ.get("S3_BUCKET")  # not set on your own machine
UPLOADS = Path(os.environ.get("UPLOAD_DIR", "uploads"))


def client():
    return boto3.client(
        "s3",
        endpoint_url=os.environ["S3_ENDPOINT"],
        region_name=os.environ["S3_REGION"],
        aws_access_key_id=os.environ["S3_KEY_ID"],
        aws_secret_access_key=os.environ["S3_SECRET"],
        config=Config(
            s3={"addressing_style": "path"},
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
        ),
    )


def save(name: str, data: bytes):
    if BUCKET:
        client().put_object(Bucket=BUCKET, Key=name, Body=data, ContentType="image/jpeg")
    else:
        UPLOADS.mkdir(exist_ok=True)
        (UPLOADS / name).write_bytes(data)


def load(name: str) -> bytes:
    if BUCKET:
        return client().get_object(Bucket=BUCKET, Key=name)["Body"].read()
    return (UPLOADS / name).read_bytes()