from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy.orm import Session
from database import SessionLocal
from services import FundService, FundHoldingService
import logging

logger = logging.getLogger(__name__)


class FundDataScheduler:
    """基金数据定时更新调度器"""

    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self._setup_jobs()

    def _setup_jobs(self):
        """设置定时任务"""
        # 每天早上4点更新基金列表和持仓信息
        self.scheduler.add_job(
            self._daily_update_job,
            trigger=CronTrigger(hour=4, minute=0),
            id='daily_fund_update',
            name='每日基金数据更新',
            replace_existing=True
        )

    def _daily_update_job(self):
        """每日更新任务"""
        logger.info("开始执行每日基金数据更新任务...")

        db = SessionLocal()
        try:
            # 1. 更新基金列表
            logger.info("步骤1: 更新基金列表...")
            fund_count = FundService.sync_funds_from_akshare(db)
            logger.info(f"基金列表更新完成，共 {fund_count} 只基金")

            # 2. 更新所有基金持仓
            logger.info("步骤2: 更新基金持仓信息...")
            holding_count = FundHoldingService.sync_all_holdings(db)
            logger.info(f"基金持仓更新完成，共 {holding_count} 条记录")

            logger.info("每日基金数据更新任务执行完成")

        except Exception as e:
            logger.error(f"每日更新任务执行失败: {str(e)}")
        finally:
            db.close()

    def start(self):
        """启动调度器"""
        self.scheduler.start()
        logger.info("基金数据定时更新调度器已启动")

    def shutdown(self):
        """关闭调度器"""
        self.scheduler.shutdown()
        logger.info("基金数据定时更新调度器已关闭")

    def trigger_update(self):
        """手动触发更新"""
        self._daily_update_job()


# 全局调度器实例
fund_scheduler = FundDataScheduler()
