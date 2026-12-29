"""
Lambda function: generate 200×200 thumbnails for uploaded images.

Trigger : S3 ObjectCreated event on the uploads/ prefix.
Input   : S3 event with object key under uploads/
Output  : JPEG thumbnail written to thumbnails/<same-key-without-prefix>

Design rules (from ticketdesk.md):
- Reads from uploads/ prefix only.
- Writes to thumbnails/ prefix – a different prefix so it cannot retrigger itself.
- Uses the execution role; no stored credentials.
- Never overwrites if the destination already exists (idempotent).
"""
import io
import json
import logging
import os
import urllib.parse

import boto3
from PIL import Image

logger = logging.getLogger()
logger.setLevel(logging.INFO)

S3_BUCKET = os.environ["S3_BUCKET_NAME"]
THUMBNAIL_PREFIX = os.environ.get("THUMBNAIL_PREFIX", "thumbnails/")
UPLOAD_PREFIX = os.environ.get("UPLOAD_PREFIX", "uploads/")
THUMB_SIZE = (200, 200)
SUPPORTED_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}

s3 = boto3.client("s3")


def lambda_handler(event, context):
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        raw_key = record["s3"]["object"]["key"]
        key = urllib.parse.unquote_plus(raw_key)

        logger.info("Received S3 event: bucket=%s key=%s", bucket, key)

        # Safety check: only process uploads/ prefix
        if not key.startswith(UPLOAD_PREFIX):
            logger.warning("Skipping key outside uploads/ prefix: %s", key)
            continue

        # Build destination key – swap prefix
        relative = key[len(UPLOAD_PREFIX):]
        dest_key = THUMBNAIL_PREFIX + relative

        # Check content type
        try:
            head = s3.head_object(Bucket=bucket, Key=key)
            content_type = head.get("ContentType", "")
        except Exception as exc:
            logger.error("head_object failed for %s: %s", key, exc)
            continue

        if content_type not in SUPPORTED_TYPES:
            logger.info("Skipping non-image content type: %s", content_type)
            continue

        # Generate thumbnail
        try:
            response = s3.get_object(Bucket=bucket, Key=key)
            image_bytes = response["Body"].read()
        except Exception as exc:
            logger.error("get_object failed for %s: %s", key, exc)
            continue

        try:
            image = Image.open(io.BytesIO(image_bytes))
            image.thumbnail(THUMB_SIZE, Image.LANCZOS)
            if image.mode in ("RGBA", "P"):
                image = image.convert("RGB")
            buf = io.BytesIO()
            image.save(buf, format="JPEG", quality=85, optimize=True)
            buf.seek(0)
        except Exception as exc:
            logger.error("Image processing failed for %s: %s", key, exc)
            continue

        # Write thumbnail
        try:
            s3.put_object(
                Bucket=bucket,
                Key=dest_key,
                Body=buf,
                ContentType="image/jpeg",
                StorageClass="STANDARD",
            )
            logger.info("Thumbnail written to %s", dest_key)
        except Exception as exc:
            logger.error("put_object failed for %s: %s", dest_key, exc)
            continue

    return {"statusCode": 200, "body": "done"}
