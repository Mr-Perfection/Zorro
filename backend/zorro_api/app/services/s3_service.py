"""
AWS S3 Service for storing report content
"""

import json
import asyncio
from typing import Optional, Dict, Any
from datetime import datetime
import boto3
from botocore.exceptions import ClientError
import aioboto3
import structlog
from app.config import settings

logger = structlog.get_logger()


class S3Service:
    """Service for storing and retrieving report content from AWS S3"""
    
    def __init__(self):
        self.region = settings.aws_region
        self.use_localstack = settings.use_localstack
        
        # Determine bucket name based on environment
        if settings.is_production:
            self.bucket_name = "zorro-prod"
            self.reports_prefix = "reports/"
        else:
            self.bucket_name = "zorro-dev"
            self.reports_prefix = "reports/"
        
        # Set endpoint URL for LocalStack if configured
        self.endpoint_url = None
        if settings.use_localstack or settings.s3_endpoint_url:
            self.endpoint_url = settings.s3_endpoint_url or "http://localhost:4566"
            
        # Create session with credentials if provided
        session_kwargs = {"region_name": self.region}
        if settings.aws_access_key_id and settings.aws_secret_access_key:
            session_kwargs.update({
                "aws_access_key_id": settings.aws_access_key_id,
                "aws_secret_access_key": settings.aws_secret_access_key,
            })
            
        self.session = aioboto3.Session(**session_kwargs)
        
        # Sync client for setup operations
        self.sync_session = boto3.Session(**session_kwargs)
        
    async def create_bucket_if_not_exists(self) -> bool:
        """Create S3 bucket if it doesn't exist"""
        async with self.session.client("s3", endpoint_url=self.endpoint_url) as s3:
            try:
                # Check if bucket exists
                await s3.head_bucket(Bucket=self.bucket_name)
                logger.info("Bucket already exists", bucket=self.bucket_name)
                return True
            except ClientError as e:
                error_code = e.response["Error"]["Code"]
                if error_code == "404":
                    # Bucket doesn't exist, create it
                    try:
                        if self.region == "us-east-1":
                            # us-east-1 doesn't accept LocationConstraint
                            await s3.create_bucket(Bucket=self.bucket_name)
                        else:
                            await s3.create_bucket(
                                Bucket=self.bucket_name,
                                CreateBucketConfiguration={"LocationConstraint": self.region}
                            )
                        logger.info("Created S3 bucket", bucket=self.bucket_name)
                        
                        # Set bucket versioning (optional but recommended)
                        await s3.put_bucket_versioning(
                            Bucket=self.bucket_name,
                            VersioningConfiguration={"Status": "Enabled"}
                        )
                        return True
                    except ClientError as create_error:
                        logger.error("Failed to create bucket", error=str(create_error))
                        raise
                else:
                    logger.error("Failed to check bucket", error=str(e))
                    raise
                    
    async def store_report(
        self, 
        report_id: str, 
        content: Dict[str, Any],
        metadata: Optional[Dict[str, str]] = None
    ) -> str:
        """
        Store report content in S3
        
        Args:
            report_id: Unique report identifier
            content: Report content to store
            metadata: Optional metadata to attach to the object
            
        Returns:
            S3 URL of the stored report
        """
        # Ensure bucket exists
        await self.create_bucket_if_not_exists()
        
        # Generate S3 key
        timestamp = datetime.utcnow().strftime("%Y/%m/%d")
        key = f"{self.reports_prefix}{timestamp}/{report_id}.json"
        
        async with self.session.client("s3", endpoint_url=self.endpoint_url) as s3:
            try:
                # Prepare metadata
                object_metadata = {
                    "ContentType": "application/json",
                    "report_id": report_id,
                    "created_at": datetime.utcnow().isoformat()
                }
                if metadata:
                    object_metadata.update(metadata)
                
                # Store the report
                await s3.put_object(
                    Bucket=self.bucket_name,
                    Key=key,
                    Body=json.dumps(content, indent=2),
                    ContentType="application/json",
                    Metadata=object_metadata,
                    # ServerSideEncryption="AES256"  # Enable server-side encryption
                )
                
                # Generate URL (use CloudFront or direct S3 URL based on config)
                if self.endpoint_url:
                    # LocalStack URL
                    url = f"{self.endpoint_url}/{self.bucket_name}/{key}"
                else:
                    # AWS S3 URL
                    url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{key}"
                
                logger.info(
                    "Stored report in S3",
                    report_id=report_id,
                    bucket=self.bucket_name,
                    key=key,
                    url=url
                )
                return url
                
            except ClientError as e:
                logger.error("Failed to store report in S3", error=str(e))
                raise
                
    async def retrieve_report(self, report_id: str, s3_url: Optional[str] = None) -> Dict[str, Any]:
        """
        Retrieve report content from S3
        
        Args:
            report_id: Report identifier
            s3_url: Optional S3 URL (if not provided, will search for it)
            
        Returns:
            Report content
        """
        async with self.session.client("s3", endpoint_url=self.endpoint_url) as s3:
            try:
                if s3_url:
                    # Extract key from URL
                    if self.endpoint_url and self.endpoint_url in s3_url:
                        # LocalStack URL format
                        key = s3_url.replace(f"{self.endpoint_url}/{self.bucket_name}/", "")
                    else:
                        # AWS URL format
                        key = s3_url.replace(f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/", "")
                else:
                    # Search for the report by listing objects with prefix
                    prefix = f"{self.reports_prefix}"
                    paginator = s3.get_paginator("list_objects_v2")
                    found_key = None
                    
                    async for page in paginator.paginate(
                        Bucket=self.bucket_name,
                        Prefix=prefix
                    ):
                        for obj in page.get("Contents", []):
                            if report_id in obj["Key"]:
                                found_key = obj["Key"]
                                break
                        if found_key:
                            break
                    
                    if not found_key:
                        raise ValueError(f"Report {report_id} not found in S3")
                    key = found_key
                
                # Retrieve the object
                response = await s3.get_object(Bucket=self.bucket_name, Key=key)
                content = await response["Body"].read()
                report_data = json.loads(content)
                
                logger.info("Retrieved report from S3", report_id=report_id, key=key)
                return report_data
                
            except ClientError as e:
                logger.error("Failed to retrieve report from S3", error=str(e))
                raise
                
    async def delete_report(self, report_id: str, s3_url: Optional[str] = None) -> bool:
        """
        Delete report from S3
        
        Args:
            report_id: Report identifier
            s3_url: Optional S3 URL
            
        Returns:
            True if deleted successfully
        """
        async with self.session.client("s3", endpoint_url=self.endpoint_url) as s3:
            try:
                if s3_url:
                    # Extract key from URL
                    if self.endpoint_url and self.endpoint_url in s3_url:
                        key = s3_url.replace(f"{self.endpoint_url}/{self.bucket_name}/", "")
                    else:
                        key = s3_url.replace(f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/", "")
                else:
                    # Find the report key
                    prefix = f"{self.reports_prefix}"
                    response = await s3.list_objects_v2(
                        Bucket=self.bucket_name,
                        Prefix=prefix
                    )
                    
                    key = None
                    for obj in response.get("Contents", []):
                        if report_id in obj["Key"]:
                            key = obj["Key"]
                            break
                    
                    if not key:
                        logger.warning("Report not found in S3", report_id=report_id)
                        return False
                
                # Delete the object
                await s3.delete_object(Bucket=self.bucket_name, Key=key)
                logger.info("Deleted report from S3", report_id=report_id, key=key)
                return True
                
            except ClientError as e:
                logger.error("Failed to delete report from S3", error=str(e))
                return False

# Global instance
s3_service = S3Service()