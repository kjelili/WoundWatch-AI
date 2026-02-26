"""
S3/Object storage utilities for image handling
"""
import boto3
from botocore.exceptions import ClientError
from config import settings
from typing import BinaryIO
import uuid
from datetime import datetime


class S3Storage:
    def __init__(self):
        self.s3_client = boto3.client(
            's3',
            endpoint_url=settings.S3_ENDPOINT,
            aws_access_key_id=settings.S3_ACCESS_KEY,
            aws_secret_access_key=settings.S3_SECRET_KEY,
            region_name=settings.S3_REGION,
            use_ssl=settings.S3_USE_SSL
        )
        self.bucket = settings.S3_BUCKET
        self._ensure_bucket_exists()
    
    def _ensure_bucket_exists(self):
        """Create bucket if it doesn't exist"""
        try:
            self.s3_client.head_bucket(Bucket=self.bucket)
        except ClientError:
            # Bucket doesn't exist, create it
            try:
                self.s3_client.create_bucket(Bucket=self.bucket)
            except ClientError as e:
                print(f"Error creating bucket: {e}")
    
    def upload_image(self, file_content: BinaryIO, filename: str = None) -> str:
        """Upload an image file and return the URI"""
        if filename is None:
            filename = f"{uuid.uuid4()}.jpg"
        
        # Add timestamp prefix for organization
        date_prefix = datetime.utcnow().strftime("%Y/%m/%d")
        key = f"images/{date_prefix}/{filename}"
        
        try:
            self.s3_client.upload_fileobj(
                file_content,
                self.bucket,
                key,
                ExtraArgs={'ContentType': 'image/jpeg'}
            )
            return f"s3://{self.bucket}/{key}"
        except ClientError as e:
            raise Exception(f"Failed to upload image: {e}")
    
    def get_presigned_url(self, key: str, expiration: int = 3600) -> str:
        """Generate a presigned URL for temporary access"""
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket, 'Key': key},
                ExpiresIn=expiration
            )
            return url
        except ClientError as e:
            raise Exception(f"Failed to generate presigned URL: {e}")
    
    def delete_image(self, uri: str) -> bool:
        """Delete an image from storage"""
        try:
            # Extract key from URI
            key = uri.replace(f"s3://{self.bucket}/", "")
            self.s3_client.delete_object(Bucket=self.bucket, Key=key)
            return True
        except ClientError as e:
            print(f"Error deleting image: {e}")
            return False


# Global storage instance
storage = S3Storage()
