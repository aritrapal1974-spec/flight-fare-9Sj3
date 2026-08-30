import asyncio
import logging
import os
from datetime import datetime, timedelta, timezone
from typing import Any

from database.database import SessionLocal
from services.ingestion_service import IngestionService

logger = logging.getLogger("garuda_scheduler")


class DailyIngestionScheduler:
    """
    Production-grade daily automated ingestion scheduler.
    Designed for single-container Railway / cloud deployment.
    Runs asynchronously within the application lifecycle with execution locks
    to prevent overlapping cycles.
    """

    def __init__(self):
        self.enabled = os.getenv("DAILY_INGESTION_ENABLED", "true").lower() == "true"
        self.target_hour_utc = int(os.getenv("DAILY_INGESTION_HOUR_UTC", "2"))  # 02:00 UTC = 07:30 IST
        self.interval_hours = int(os.getenv("DAILY_INGESTION_INTERVAL_HOURS", "24"))
        self._task: asyncio.Task | None = None
        self._is_running = False
        self._last_run_timestamp: str | None = None
        self._last_run_result: dict[str, Any] | None = None
        self._next_scheduled_run: str | None = None

    def start(self):
        """Start the background scheduler task if enabled."""
        if not self.enabled:
            logger.info("[SCHEDULER] Daily automated ingestion is disabled by configuration.")
            return

        if self._task is not None and not self._task.done():
            logger.warning("[SCHEDULER] Task is already running.")
            return

        self._task = asyncio.create_task(self._scheduler_loop())
        logger.info(f"[SCHEDULER] Started daily ingestion scheduler (Target: {self.target_hour_utc:02d}:00 UTC).")

    def stop(self):
        """Cancel the background scheduler task."""
        if self._task and not self._task.done():
            self._task.cancel()
            logger.info("[SCHEDULER] Stopped daily ingestion scheduler.")

    async def trigger_manual_run(self) -> dict[str, Any]:
        """Trigger an immediate ingestion run asynchronously with locking."""
        if self._is_running:
            return {
                "success": False,
                "message": "Ingestion job is already running. Please wait for completion."
            }

        return await self._execute_job(is_manual=True)

    async def _execute_job(self, is_manual: bool = False) -> dict[str, Any]:
        self._is_running = True
        run_start = datetime.now(timezone.utc)
        logger.info(f"[SCHEDULER] Starting {'manual' if is_manual else 'scheduled'} daily ingestion cycle...")

        db = SessionLocal()
        try:
            # Run ingestion in a separate thread so it doesn't block the asyncio event loop
            result = await asyncio.to_thread(
                IngestionService.run_ingestion_cycle,
                db=db,
                target_routes=None,  # All active routes in basket
                days_ahead_list=[1, 7, 15, 30, 45],  # Standard SIH lead-time horizons
            )

            self._last_run_timestamp = run_start.isoformat()
            self._last_run_result = result
            logger.info(f"[SCHEDULER] Ingestion completed: {result.get('quotes_inserted', 0)} quotes inserted.")
            return result

        except Exception as e:
            logger.error(f"[SCHEDULER] Ingestion cycle error: {e}", exc_info=True)
            err_res = {"success": False, "error": str(e)}
            self._last_run_result = err_res
            return err_res

        finally:
            db.close()
            self._is_running = False

    async def _scheduler_loop(self):
        """Asynchronous background loop that wakes up and triggers daily ingestion."""
        while True:
            try:
                now = datetime.now(timezone.utc)
                # Calculate next scheduled run time
                target_today = now.replace(hour=self.target_hour_utc, minute=0, second=0, microsecond=0)
                if now >= target_today:
                    next_run = target_today + timedelta(days=1)
                else:
                    next_run = target_today

                self._next_scheduled_run = next_run.isoformat()
                wait_seconds = (next_run - now).total_seconds()
                logger.info(f"[SCHEDULER] Next daily ingestion scheduled for {self._next_scheduled_run} (in {wait_seconds / 3600:.1f} hours).")

                # Sleep until next scheduled run
                await asyncio.sleep(wait_seconds)

                # Execute scheduled job
                await self._execute_job(is_manual=False)

                # Short delay to ensure next calculation moves to the next day
                await asyncio.sleep(60)

            except asyncio.CancelledError:
                break
            except Exception as loop_err:
                logger.error(f"[SCHEDULER] Loop encountered error: {loop_err}", exc_info=True)
                await asyncio.sleep(300)

    def get_status(self) -> dict[str, Any]:
        """Return scheduler telemetry."""
        return {
            "enabled": self.enabled,
            "is_job_running": self._is_running,
            "target_hour_utc": self.target_hour_utc,
            "interval_hours": self.interval_hours,
            "last_run_timestamp": self._last_run_timestamp,
            "next_scheduled_run": self._next_scheduled_run,
            "last_run_summary": self._last_run_result
        }


scheduler = DailyIngestionScheduler()
