"""
AWS SQS Service for task queue management with FIFO support for exactly-once processing
"""

import json
import asyncio
import hashlib
from typing import Optional, Dict, Any, List
import boto3
from botocore.exceptions import ClientError
import aioboto3
import structlog
from app.config import settings

logger = structlog.get_logger()


class SQSService:
    """Service for interacting with AWS SQS with FIFO support for exactly-once processing"""
    
    def __init__(self):
        self.region = settings.aws_region
        self.queue_url = settings.sqs_queue_url
        self.use_localstack = settings.use_localstack
        self.use_fifo = True  # Use FIFO queues for exactly-once processing
        
        # Set endpoint URL for LocalStack if configured
        self.endpoint_url = None
        if settings.use_localstack or settings.sqs_endpoint_url:
            self.endpoint_url = settings.sqs_endpoint_url or "http://localhost:4566"
            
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
        
    async def create_queue_if_not_exists(self, queue_name: str = "zorro-tasks") -> str:
        """Create SQS FIFO queue if it doesn't exist for exactly-once processing"""
        # FIFO queues must end with .fifo
        if self.use_fifo and not queue_name.endswith(".fifo"):
            queue_name = f"{queue_name}.fifo"
            
        async with self.session.client("sqs", endpoint_url=self.endpoint_url) as sqs:
            try:
                # Try to get queue URL first
                response = await sqs.get_queue_url(QueueName=queue_name)
                queue_url = response["QueueUrl"]
                logger.info("Queue already exists", queue_name=queue_name, queue_url=queue_url)
            except ClientError as e:
                if e.response["Error"]["Code"] == "AWS.SimpleQueueService.NonExistentQueue":
                    # Create FIFO queue with attributes for exactly-once processing
                    attributes = {
                        "DelaySeconds": "0",
                        "MessageRetentionPeriod": "86400",  # 1 day
                        "VisibilityTimeout": str(settings.task_timeout_minutes * 60),
                        "ReceiveMessageWaitTimeSeconds": "20",  # Long polling
                    }
                    
                    if self.use_fifo:
                        attributes.update({
                            "FifoQueue": "true",
                            "ContentBasedDeduplication": "true",  # Enable deduplication
                            "DeduplicationScope": "queue",  # Queue-level deduplication
                            "FifoThroughputLimit": "perQueue",  # Higher throughput
                        })
                    
                    response = await sqs.create_queue(
                        QueueName=queue_name,
                        Attributes=attributes
                    )
                    queue_url = response["QueueUrl"]
                    logger.info(
                        "Created new queue", 
                        queue_name=queue_name, 
                        queue_url=queue_url,
                        fifo=self.use_fifo
                    )
                else:
                    raise
                    
            # Update settings with queue URL
            settings.sqs_queue_url = queue_url
            return queue_url
            
    async def send_message(
        self, 
        message_body: Dict[str, Any], 
        delay_seconds: int = 0,
        message_group_id: Optional[str] = None,
        deduplication_id: Optional[str] = None
    ) -> str:
        """
        Send a message to SQS queue with deduplication support
        
        Args:
            message_body: The message content
            delay_seconds: Delay before message becomes available
            message_group_id: FIFO group ID (required for FIFO queues)
            deduplication_id: Unique ID to prevent duplicate messages
        """
        if not self.queue_url:
            await self.create_queue_if_not_exists()
            self.queue_url = settings.sqs_queue_url
            
        async with self.session.client("sqs", endpoint_url=self.endpoint_url) as sqs:
            try:
                send_kwargs = {
                    "QueueUrl": self.queue_url,
                    "MessageBody": json.dumps(message_body),
                }
                
                # FIFO queue parameters
                if self.use_fifo:
                    # Use task type as message group for ordering
                    if not message_group_id:
                        message_group_id = message_body.get("type", "default")
                    send_kwargs["MessageGroupId"] = message_group_id
                    
                    # Generate deduplication ID if not provided
                    # This ensures exactly-once processing
                    if not deduplication_id:
                        # Create hash of message content for deduplication
                        content_hash = hashlib.sha256(
                            json.dumps(message_body, sort_keys=True).encode()
                        ).hexdigest()
                        deduplication_id = f"{message_body.get('id', '')}-{content_hash}"
                    send_kwargs["MessageDeduplicationId"] = deduplication_id
                else:
                    # Standard queue can use delay
                    send_kwargs["DelaySeconds"] = delay_seconds
                
                response = await sqs.send_message(**send_kwargs)
                message_id = response["MessageId"]
                logger.info(
                    "Sent message to SQS", 
                    message_id=message_id, 
                    task_type=message_body.get("type"),
                    deduplication_id=deduplication_id
                )
                return message_id
            except ClientError as e:
                logger.error("Failed to send message to SQS", error=str(e))
                raise
                
    async def receive_messages(self, max_messages: int = 1, wait_time: int = 20) -> List[Dict[str, Any]]:
        """Receive messages from SQS queue"""
        if not self.queue_url:
            await self.create_queue_if_not_exists()
            self.queue_url = settings.sqs_queue_url
            
        async with self.session.client("sqs", endpoint_url=self.endpoint_url) as sqs:
            try:
                response = await sqs.receive_message(
                    QueueUrl=self.queue_url,
                    MaxNumberOfMessages=max_messages,
                    WaitTimeSeconds=wait_time,
                    AttributeNames=["All"],
                    MessageAttributeNames=["All"],
                )
                
                messages = []
                for message in response.get("Messages", []):
                    try:
                        body = json.loads(message["Body"])
                        message_data = {
                            "message_id": message["MessageId"],
                            "receipt_handle": message["ReceiptHandle"],
                            "body": body,
                            "attributes": message.get("Attributes", {}),
                        }
                        
                        # Add FIFO-specific attributes if present
                        if "MessageGroupId" in message.get("Attributes", {}):
                            message_data["message_group_id"] = message["Attributes"]["MessageGroupId"]
                        if "MessageDeduplicationId" in message.get("Attributes", {}):
                            message_data["deduplication_id"] = message["Attributes"]["MessageDeduplicationId"]
                            
                        messages.append(message_data)
                    except json.JSONDecodeError as e:
                        logger.error("Failed to parse message body", error=str(e), message=message)
                        
                return messages
            except ClientError as e:
                logger.error("Failed to receive messages from SQS", error=str(e))
                raise
                
    async def delete_message(self, receipt_handle: str) -> bool:
        """Delete a message from SQS queue (confirms successful processing)"""
        if not self.queue_url:
            raise ValueError("Queue URL not configured")
            
        async with self.session.client("sqs", endpoint_url=self.endpoint_url) as sqs:
            try:
                await sqs.delete_message(
                    QueueUrl=self.queue_url,
                    ReceiptHandle=receipt_handle,
                )
                logger.info("Deleted message from SQS", receipt_handle=receipt_handle)
                return True
            except ClientError as e:
                logger.error("Failed to delete message from SQS", error=str(e))
                return False
                
    async def change_message_visibility(self, receipt_handle: str, visibility_timeout: int) -> bool:
        """
        Change message visibility timeout (extend processing time)
        This prevents the message from being redelivered while still being processed
        """
        if not self.queue_url:
            raise ValueError("Queue URL not configured")
            
        async with self.session.client("sqs", endpoint_url=self.endpoint_url) as sqs:
            try:
                await sqs.change_message_visibility(
                    QueueUrl=self.queue_url,
                    ReceiptHandle=receipt_handle,
                    VisibilityTimeout=visibility_timeout,
                )
                logger.info("Changed message visibility", receipt_handle=receipt_handle, timeout=visibility_timeout)
                return True
            except ClientError as e:
                logger.error("Failed to change message visibility", error=str(e))
                return False
                
    async def get_queue_attributes(self) -> Dict[str, Any]:
        """Get queue attributes"""
        if not self.queue_url:
            await self.create_queue_if_not_exists()
            self.queue_url = settings.sqs_queue_url
            
        async with self.session.client("sqs", endpoint_url=self.endpoint_url) as sqs:
            try:
                response = await sqs.get_queue_attributes(
                    QueueUrl=self.queue_url,
                    AttributeNames=["All"],
                )
                return response.get("Attributes", {})
            except ClientError as e:
                logger.error("Failed to get queue attributes", error=str(e))
                raise
                
    def create_localstack_queue_sync(self, queue_name: str = "zorro-tasks") -> str:
        """Create LocalStack queue synchronously (for testing)"""
        if self.use_fifo and not queue_name.endswith(".fifo"):
            queue_name = f"{queue_name}.fifo"
            
        client = self.sync_session.client("sqs", endpoint_url="http://localhost:4566")
        try:
            attributes = {
                "DelaySeconds": "0",
                "MessageRetentionPeriod": "86400",
                "VisibilityTimeout": "300",
                "ReceiveMessageWaitTimeSeconds": "20",
            }
            
            if self.use_fifo:
                attributes.update({
                    "FifoQueue": "true",
                    "ContentBasedDeduplication": "true",
                })
            
            response = client.create_queue(
                QueueName=queue_name,
                Attributes=attributes
            )
            return response["QueueUrl"]
        except ClientError as e:
            if "QueueAlreadyExists" in str(e):
                response = client.get_queue_url(QueueName=queue_name)
                return response["QueueUrl"]
            raise


# Global instance
sqs_service = SQSService()