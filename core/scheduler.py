"""定时调度模块 - 基于 APScheduler 的轻量级调度器"""
import logging
from typing import Callable

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.events import EVENT_JOB_EXECUTED, EVENT_JOB_ERROR

from config.settings import settings

logger = logging.getLogger(__name__)


class TaskScheduler:
    """封装 APScheduler，提供简单的 cron 调度注册"""

    def __init__(self) -> None:
        self.scheduler = BackgroundScheduler(timezone=settings.SCHEDULE_TIMEZONE)
        self._register_listeners()

    def _register_listeners(self) -> None:
        """注册任务执行监听器，用于日志记录"""
        def job_executed(event):
            logger.info("Job %s executed successfully", event.job_id)

        def job_error(event):
            logger.error("Job %s failed: %s", event.job_id, event.exception)

        self.scheduler.add_listener(job_executed, EVENT_JOB_EXECUTED)
        self.scheduler.add_listener(job_error, EVENT_JOB_ERROR)

    def add_daily_job(self, func: Callable, hour: int = None, minute: int = None, job_id: str = "daily_task"):
        """
        注册每日定时任务。

        :param func: 任务函数（无参数）
        :param hour: 触发小时（默认取 settings.SCHEDULE_HOUR）
        :param minute: 触发分钟（默认取 settings.SCHEDULE_MINUTE）
        :param job_id: 任务唯一标识
        """
        hour = hour if hour is not None else settings.SCHEDULE_HOUR
        minute = minute if minute is not None else settings.SCHEDULE_MINUTE

        trigger = CronTrigger(hour=hour, minute=minute)
        self.scheduler.add_job(func, trigger, id=job_id, replace_existing=True)
        logger.info("Daily job registered | id=%s | time=%02d:%02d | tz=%s",
                    job_id, hour, minute, settings.SCHEDULE_TIMEZONE)

    def add_interval_job(self, func: Callable, minutes: int = 60, job_id: str = "interval_task"):
        """注册间隔任务（用于测试或高频场景）"""
        from apscheduler.triggers.interval import IntervalTrigger
        trigger = IntervalTrigger(minutes=minutes)
        self.scheduler.add_job(func, trigger, id=job_id, replace_existing=True)
        logger.info("Interval job registered | id=%s | interval=%s min", job_id, minutes)

    def start(self) -> None:
        """启动调度器（后台线程）"""
        self.scheduler.start()
        logger.info("Scheduler started")

    def shutdown(self, wait: bool = True) -> None:
        """关闭调度器"""
        self.scheduler.shutdown(wait=wait)
        logger.info("Scheduler shutdown")

    def list_jobs(self):
        """列出当前所有已注册任务"""
        return self.scheduler.get_jobs()
