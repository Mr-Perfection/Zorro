"""
SQS-based report generation worker for ECS Fargate
Processes messages from SQS FIFO queue and generates user-specific reports
Handles failures gracefully with idempotent operations
"""

import asyncio
import signal
import json
import hashlib
from datetime import datetime, timezone, date
from typing import Optional, Dict, Any
import structlog
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.config import settings
from app.services.llm_service import LLMService
from app.services.stock_service import StockService
from app.services.sqs_service import SQSService
from app.services.s3_service import S3Service
from app.models.report import Report
from app.models.task import Task
from app.models.user import User

# Setup logging
logger = structlog.get_logger()


class SQSReportWorker:
    """
    Worker for processing report generation tasks from SQS.
    Each user can generate multiple reports for any stock.
    Handles failures and retries gracefully with idempotent operations.
    """
    
    def __init__(self):
        self.running = True
        self.worker_id = f"sqs-worker-{datetime.now(timezone.utc).timestamp()}"
        
        # Initialize services
        self.llm_service = LLMService()
        self.stock_service = StockService()
        self.sqs_service = SQSService()
        self.s3_service = S3Service()
        
        # Setup database
        self.engine = create_async_engine(
            settings.database_url_async,
            echo=False,
            pool_size=5,
            max_overflow=10,
        )
        self.async_session = async_sessionmaker(
            self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._handle_shutdown)
        signal.signal(signal.SIGTERM, self._handle_shutdown)
    
    def _handle_shutdown(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"Received shutdown signal {signum}")
        self.running = False
    
    async def run(self):
        """
        Main worker loop for processing SQS messages.
        Continuously polls the queue and processes messages.
        """
        logger.info(
            "SQS Report worker started",
            worker_id=self.worker_id,
            queue_url=settings.sqs_queue_url
        )
        
        # Ensure queue exists
        if not settings.sqs_queue_url:
            queue_url = await self.sqs_service.create_queue_if_not_exists("zorro-report-generation")
            logger.info(f"Created/verified queue: {queue_url}")
        
        while self.running:
            try:
                # Receive messages from SQS (long polling)
                messages = await self.sqs_service.receive_messages(
                    max_messages=1,  # Process one at a time for long-running tasks
                    wait_time=20  # Long polling
                )
                
                if messages:
                    for message in messages:
                        await self.process_message(message)
                else:
                    # No messages, continue polling
                    logger.debug("No messages in queue")
                    
            except Exception as e:
                logger.error(f"Error in worker loop: {e}")
                await asyncio.sleep(5)  # Brief pause before retrying
        
        logger.info("SQS Report worker stopped")
    
    async def process_message(self, message: Dict[str, Any]):
        """Process a single SQS message with proper error handling"""
        receipt_handle = message["receipt_handle"]
        body = message["body"]
        message_id = message["message_id"]
        
        logger.info(
            "Processing message",
            message_id=message_id,
            type=body.get("type"),
            symbol=body.get("symbol"),
            user_id=body.get("user_id"),
            task_id=body.get("task_id")
        )
        
        try:
            # Extract and validate all required fields
            task_type = body.get("type")
            symbol = body.get("symbol")
            user_id = body.get("user_id")
            task_id = body.get("task_id")
            
            # Comprehensive input validation
            validation_errors = []
            
            if not task_type:
                validation_errors.append("Missing required field: type")
            elif task_type != "report_generation":
                validation_errors.append(f"Invalid task type: {task_type}")
            
            if not symbol:
                validation_errors.append("Missing required field: symbol")
            elif not isinstance(symbol, str) or len(symbol) == 0 or len(symbol) > 10:
                validation_errors.append(f"Invalid symbol: {symbol}")
            
            if not user_id:
                validation_errors.append("Missing required field: user_id")
            elif not isinstance(user_id, str):
                validation_errors.append(f"Invalid user_id type: {type(user_id)}")
            
            if not task_id:
                validation_errors.append("Missing required field: task_id")
            elif not isinstance(task_id, str):
                validation_errors.append(f"Invalid task_id type: {type(task_id)}")
            
            # If validation fails, log errors and delete the message (it's invalid)
            if validation_errors:
                logger.error(
                    "Message validation failed",
                    message_id=message_id,
                    errors=validation_errors,
                    body=body
                )
                # Delete invalid message - it will never be processable
                await self.sqs_service.delete_message(receipt_handle)
                
                # Mark task as failed if task_id is present
                if task_id and isinstance(task_id, str):
                    await self.update_task_status(
                        task_id, 
                        "failed", 
                        {"error": f"Validation failed: {', '.join(validation_errors)}"}
                    )
                return
            
            # Normalize symbol to uppercase
            symbol = symbol.upper()
            
            # Check if task is already completed (idempotency check)
            task_status = await self.check_task_status(task_id)
            if task_status == "completed":
                logger.info(
                    "Task already completed",
                    task_id=task_id,
                    user_id=user_id,
                    symbol=symbol
                )
                await self.sqs_service.delete_message(receipt_handle)
                return
            elif task_status == "failed":
                # Reset task status for retry
                await self.update_task_status(task_id, "processing")
            
            # Generate the report for this user
            result = await self.generate_user_report(symbol, user_id, task_id)
            
            # Mark task as completed
            await self.update_task_status(task_id, "completed", result)
            
            # Successfully processed, delete message from queue
            await self.sqs_service.delete_message(receipt_handle)
            
            logger.info(
                "Message processed successfully",
                message_id=message_id,
                report_id=result["report_id"],
                user_id=user_id
            )
            
        except asyncio.TimeoutError:
            logger.error(f"Message {message_id} processing timed out")
            if task_id and isinstance(task_id, str):
                await self.update_task_status(task_id, "failed", {"error": "Timeout"})
            # Message will become visible again after visibility timeout
            
        except Exception as e:
            logger.error(
                f"Failed to process message {message_id}: {e}",
                error=str(e),
                user_id=body.get("user_id"),
                task_id=body.get("task_id")
            )
            if task_id and isinstance(task_id, str):
                await self.update_task_status(task_id, "failed", {"error": str(e)})
            # Message will become visible again after visibility timeout
            # After max retries, it will go to DLQ
    
    async def check_task_status(self, task_id: str) -> Optional[str]:
        """Check the status of a task for idempotency"""
        try:
            async with self.async_session() as session:
                result = await session.execute(
                    select(Task).where(Task.id == task_id)
                )
                task = result.scalar_one_or_none()
                return task.status if task else None
        except Exception as e:
            logger.error(f"Failed to check task status: {e}")
            return None
    
    async def update_task_status(self, task_id: str, status: str, result: Optional[Dict] = None):
        """Update task status in database"""
        try:
            async with self.async_session() as session:
                result_query = await session.execute(
                    select(Task).where(Task.id == task_id)
                )
                task = result_query.scalar_one_or_none()
                if task:
                    task.status = status
                    if result:
                        task.result = result
                    if status == "completed":
                        task.completed_at = datetime.now(timezone.utc)
                    elif status == "processing":
                        task.started_at = datetime.now(timezone.utc)
                    await session.commit()
                else:
                    logger.warning(f"Task {task_id} not found in database")
        except Exception as e:
            logger.error(f"Failed to update task status: {e}")
    
    async def generate_user_report(
        self, 
        symbol: str, 
        user_id: str,
        task_id: str  # Now required, not optional
    ) -> Dict[str, Any]:
        """
        Generate report for a specific user with proper error handling.
        Uses database-first approach to prevent orphaned S3 objects.
        """
        
        # Generate a unique report ID based on user, symbol, and timestamp
        timestamp = datetime.now(timezone.utc).isoformat()
        report_id_base = f"{user_id}-{symbol}-{timestamp}"
        report_id_hash = hashlib.sha256(report_id_base.encode()).hexdigest()[:8]
        report_id = f"{user_id}-{symbol}-{date.today().isoformat()}-{report_id_hash}"
        
        # Get stock data
        logger.info(f"Fetching stock data for {symbol}")
        stock_info = await self.stock_service.get_stock_info(symbol)
        
        if not stock_info:
            raise ValueError(f"Could not get stock info for {symbol}")
        
        # Get user information for personalization
        async with self.async_session() as session:
            result = await session.execute(
                select(User).where(User.id == user_id)
            )
            user = result.scalar_one_or_none()
            if not user:
                raise ValueError(f"User {user_id} not found")
            user_email = user.email
        
        # Generate analysis with LLM
        logger.info(f"Generating LLM analysis for {symbol} for user {user_email}")
        analysis = await self.llm_service.generate_analysis(symbol, stock_info)
        
        # Add user context to the analysis
        analysis["generated_for_user"] = user_email
        analysis["user_id"] = str(user_id)
        analysis["report_id"] = report_id
        analysis["timestamp"] = timestamp
        analysis["task_id"] = task_id
        
        # First, create the database record with placeholder for S3 URL
        # This ensures we have a record even if S3 upload fails
        async with self.async_session() as session:
            try:
                report = Report(
                    user_id=user_id,
                    stock_symbol=symbol,
                    date=date.today(),
                    recommendation=analysis.get("recommendation"),
                    confidence_score=analysis.get("confidence_score"),
                    content_url=None,  # Will update after S3 upload
                    provider_used=analysis.get("provider", "openai"),
                    task_id=task_id
                )
                session.add(report)
                await session.commit()
                db_report_id = report.id
                
                logger.info(
                    "Database record created",
                    report_id=db_report_id,
                    user_id=user_id,
                    symbol=symbol,
                    task_id=task_id
                )
            except IntegrityError as e:
                # Handle potential race condition or duplicate
                logger.warning(f"Database integrity error: {e}")
                # Try to find existing report for this task
                result = await session.execute(
                    select(Report).where(
                        Report.user_id == user_id,
                        Report.task_id == task_id
                    ).order_by(Report.generated_at.desc())
                )
                existing = result.first()
                if existing:
                    logger.info(
                        "Found existing report for task",
                        task_id=task_id,
                        report_id=existing[0].id
                    )
                    return {
                        "report_id": str(existing[0].id),
                        "user_id": str(user_id),
                        "symbol": symbol,
                        "s3_url": existing[0].content_url,
                        "provider": existing[0].provider_used
                    }
                else:
                    raise
        
        # Now upload to S3
        try:
            s3_url = await self.s3_service.store_report(
                report_id=report_id,
                content=analysis,
                metadata={
                    "symbol": symbol,
                    "user_id": str(user_id),
                    "user_email": user_email,
                    "task_id": task_id,
                    "db_report_id": str(db_report_id)
                }
            )
            
            logger.info(f"Stored report in S3: {s3_url}")
            
            # Update the database record with S3 URL
            async with self.async_session() as session:
                result = await session.execute(
                    select(Report).where(Report.id == db_report_id)
                )
                report = result.scalar_one()
                report.content_url = s3_url
                await session.commit()
                
                logger.info(
                    "Report generation complete",
                    report_id=db_report_id,
                    user_id=user_id,
                    symbol=symbol,
                    s3_url=s3_url,
                    task_id=task_id
                )
                
                return {
                    "report_id": str(db_report_id),
                    "user_id": str(user_id),
                    "symbol": symbol,
                    "s3_url": s3_url,
                    "provider": analysis.get("provider")
                }
                
        except Exception as e:
            # S3 upload failed, but we have the database record
            # Mark it as failed or incomplete
            logger.error(f"S3 upload failed: {e}")
            async with self.async_session() as session:
                result = await session.execute(
                    select(Report).where(Report.id == db_report_id)
                )
                report = result.scalar_one()
                # Store error in content_url field temporarily
                report.content_url = f"error://S3_UPLOAD_FAILED/{str(e)[:100]}"
                await session.commit()
            raise
    
    async def extend_visibility_timeout(self, receipt_handle: str, extension_seconds: int = 300):
        """Extend message visibility timeout for long-running tasks"""
        try:
            await self.sqs_service.change_message_visibility(
                receipt_handle=receipt_handle,
                visibility_timeout=extension_seconds
            )
            logger.info(f"Extended visibility timeout by {extension_seconds} seconds")
        except Exception as e:
            logger.error(f"Failed to extend visibility timeout: {e}")


# Main entry point
if __name__ == "__main__":
    worker = SQSReportWorker()
    asyncio.run(worker.run())