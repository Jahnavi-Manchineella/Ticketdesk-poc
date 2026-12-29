"""
S3 helper – generates presigned PUT URLs using the ECS task role (no stored keys).
In local development boto3 falls back to ~/.aws/credentials or env vars.
"""
import boto3
from botocore.exceptions import ClientError

from app.config import get_settings

settings = get_settings()


def _s3_client():
    return boto3.client("s3", region_name=settings.aws_region)


def generate_presigned_put(
    s3_key: str,
    content_type: str,
    expires_in: int,
) -> str:
    """
    Generate a presigned PUT URL for direct browser-to-S3 upload.

    The URL expires after `expires_in` seconds.
    The browser must include the Content-Type header matching `content_type`.
    """
    client = _s3_client()
    try:
        url = client.generate_presigned_url(
            ClientMethod="put_object",
            Params={
                "Bucket": settings.s3_bucket_name,
                "Key": s3_key,
                "ContentType": content_type,
            },
            ExpiresIn=expires_in,
            HttpMethod="PUT",
        )
    except ClientError as exc:
        raise RuntimeError(f"Could not generate presigned URL: {exc}") from exc
    return url
