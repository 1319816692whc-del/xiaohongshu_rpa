import asyncio
import logging
from datetime import datetime
from app.services.collector import collector

logger = logging.getLogger(__name__)


class Scheduler:
    def __init__(self):
        self._running = False
        self._task = None

    async def start(self):
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._run())
        logger.info("调度器已启动")

    async def stop(self):
        self._running = False
        if self._task:
            self._task.cancel()
        logger.info("调度器已停止")

    async def _run(self):
        while self._running:
            try:
                now = datetime.now()
                if now.hour == 0 and now.minute == 0:
                    collector.reset_daily_counts()
                    logger.info("每日计数已重置")
                await asyncio.sleep(60)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"调度器异常: {e}")
                await asyncio.sleep(30)


scheduler = Scheduler()
