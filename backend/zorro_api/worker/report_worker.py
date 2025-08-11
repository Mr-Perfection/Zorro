"""
Report generation worker - processes long-running tasks
"""

import asyncio
import signal
from datetime import datetime, timezone
from typing import Optional
import structlog
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import text

from app.config import settings
from app.services.llm_service import LLMService
from app.services.stock_service import StockService
from app.models.task import Task
from app.models.report import Report

# Setup logging
logger = structlog.get_logger()


class ReportWorker:
    """
    Worker for processing report generation tasks.
    Uses PostgreSQL as queue with SELECT FOR UPDATE SKIP LOCKED pattern.
    """
    
    def __init__(self):
        self.running = True
        self.worker_id = f"worker-{datetime.now(timezone.utc).timestamp()}"
        
        # Initialize services
        self.llm_service = LLMService()
        self.stock_service = StockService()
        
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
        Main worker loop.
        In production (triggered mode), processes all pending tasks once.
        In development (polling mode), continuously polls for new tasks.
        """
        logger.info(
            f"Report worker started",
            worker_id=self.worker_id,
            mode=settings.worker_mode
        )
        
        if settings.worker_mode == "triggered":
            # Production: Process all pending tasks once (triggered by EventBridge)
            await self.process_all_pending()
        else:
            # Development: Poll continuously
            while self.running:
                try:
                    await self.process_next_task()
                    await asyncio.sleep(settings.worker_poll_interval)
                except Exception as e:
                    logger.error(f"Error in worker loop: {e}")
                    await asyncio.sleep(settings.worker_poll_interval)
        
        logger.info("Report worker stopped")
    
    async def process_all_pending(self):
        """Process all pending tasks (production mode)"""
        processed = 0
        while self.running:
            task = await self.claim_next_task()
            if not task:
                break
            
            await self.process_task(task)
            processed += 1
        
        logger.info(f"Processed {processed} tasks")
    
    async def process_next_task(self):
        """Process single task (development mode)"""
        task = await self.claim_next_task()
        if task:
            await self.process_task(task)
    
    async def claim_next_task(self) -> Optional[Task]:
        """
        Claim next pending task using PostgreSQL row-level locking.
        This ensures no two workers process the same task.
        """
        async with self.async_session() as session:
            try:
                # Use raw SQL for SELECT FOR UPDATE SKIP LOCKED
                result = await session.execute(
                    text("""
                        UPDATE tasks
                        SET status = 'processing',
                            locked_at = NOW(),
                            locked_by = :worker_id,
                            started_at = NOW(),
                            attempts = attempts + 1
                        WHERE id = (
                            SELECT id FROM tasks
                            WHERE status = 'pending'
                            AND type = 'report_generation'
                            AND (locked_at IS NULL OR locked_at < NOW() - INTERVAL '1 hour')
                            ORDER BY created_at
                            FOR UPDATE SKIP LOCKED
                            LIMIT 1
                        )
                        RETURNING *
                    """),
                    {"worker_id": self.worker_id}
                )
                
                row = result.fetchone()
                if row:
                    logger.info(f"Claimed task {row.id}")
                    return row
                
                return None
                
            except Exception as e:
                logger.error(f"Error claiming task: {e}")
                await session.rollback()
                return None
    
    async def process_task(self, task_row):
        """Process a report generation task"""
        task_id = task_row.id
        symbol = task_row.payload.get("symbol")
        
        logger.info(f"Processing task {task_id} for symbol {symbol}")
        
        try:
            # Generate report with timeout
            result = await asyncio.wait_for(
                self.generate_report(symbol),
                timeout=settings.task_timeout_minutes * 60
            )
            
            # Mark task as completed
            await self.mark_task_completed(task_id, result)
            logger.info(f"Task {task_id} completed successfully")
            
        except asyncio.TimeoutError:
            await self.mark_task_failed(
                task_id,
                f"Timeout after {settings.task_timeout_minutes} minutes"
            )
            logger.error(f"Task {task_id} timed out")
            
        except Exception as e:
            # Check if we should retry
            if task_row.attempts < task_row.max_attempts:
                await self.mark_task_pending(task_id)
                logger.warning(f"Task {task_id} failed, will retry: {e}")
            else:
                await self.mark_task_failed(task_id, str(e))
                logger.error(f"Task {task_id} failed after all retries: {e}")
    
    async def generate_report(self, symbol: str) -> dict:
        """Generate report using LLM service"""
        # Get stock data
        stock_info = await self.stock_service.get_stock_info(symbol)
        
        if not stock_info:
            raise ValueError(f"Could not get stock info for {symbol}")
        
        # Generate analysis with LLM
        analysis = await self.llm_service.generate_analysis(symbol, stock_info)
        
        # Store report in database
        async with self.async_session() as session:
            report = Report(
                stock_symbol=symbol,
                date=datetime.now(timezone.utc).date(),
                recommendation=analysis.get("recommendation"),
                confidence_score=analysis.get("confidence_score"),
                content=analysis
            )
            session.add(report)
            await session.commit()
            
            return {
                "report_id": str(report.id),
                "symbol": symbol,
                "provider": analysis.get("provider")
            }
    
    async def mark_task_completed(self, task_id: str, result: dict):
        """Mark task as completed"""
        async with self.async_session() as session:
            await session.execute(
                text("""
                    UPDATE tasks
                    SET status = 'completed',
                        result = :result,
                        completed_at = NOW(),
                        provider_used = :provider
                    WHERE id = :task_id
                """),
                {
                    "task_id": task_id,
                    "result": result,
                    "provider": result.get("provider")
                }
            )
            await session.commit()
    
    async def mark_task_failed(self, task_id: str, error: str):
        """Mark task as failed"""
        async with self.async_session() as session:
            await session.execute(
                text("""
                    UPDATE tasks
                    SET status = 'failed',
                        error = :error,
                        completed_at = NOW()
                    WHERE id = :task_id
                """),
                {"task_id": task_id, "error": error}
            )
            await session.commit()
    
    async def mark_task_pending(self, task_id: str):
        """Reset task to pending for retry"""
        async with self.async_session() as session:
            await session.execute(
                text("""
                    UPDATE tasks
                    SET status = 'pending',
                        locked_at = NULL,
                        locked_by = NULL,
                        started_at = NULL
                    WHERE id = :task_id
                """),
                {"task_id": task_id}
            )
            await session.commit()


# Main entry point
if __name__ == "__main__":
    worker = ReportWorker()
    asyncio.run(worker.run())