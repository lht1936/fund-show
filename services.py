from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from models import Fund, FundHolding
from schemas import FundCreate, FundHoldingCreate
from data_fetcher import fund_data_fetcher
import logging

logger = logging.getLogger(__name__)


class FundService:
    """基金数据服务"""

    @staticmethod
    def get_fund_by_code(db: Session, fund_code: str) -> Optional[Fund]:
        """根据基金代码获取基金"""
        return db.query(Fund).filter(Fund.fund_code == fund_code).first()

    @staticmethod
    def get_funds(db: Session, skip: int = 0, limit: int = 100) -> tuple:
        """获取基金列表"""
        total = db.query(func.count(Fund.id)).scalar()
        funds = db.query(Fund).offset(skip).limit(limit).all()
        return total, funds

    @staticmethod
    def create_or_update_fund(db: Session, fund_data: dict) -> Fund:
        """创建或更新基金信息"""
        fund = FundService.get_fund_by_code(db, fund_data['fund_code'])

        if fund:
            # 更新现有基金
            for key, value in fund_data.items():
                if value is not None and hasattr(fund, key):
                    setattr(fund, key, value)
        else:
            # 创建新基金
            fund = Fund(**fund_data)
            db.add(fund)

        db.commit()
        db.refresh(fund)
        return fund

    @staticmethod
    def sync_funds_from_akshare(db: Session) -> int:
        """从akshare同步基金列表"""
        logger.info("开始同步基金列表...")

        funds_data = fund_data_fetcher.fetch_all_overseas_funds_with_nav()

        count = 0
        for fund_data in funds_data:
            try:
                FundService.create_or_update_fund(db, fund_data)
                count += 1
            except Exception as e:
                logger.error(f"同步基金 {fund_data.get('fund_code')} 失败: {str(e)}")

        logger.info(f"成功同步 {count} 只基金")
        return count


class FundHoldingService:
    """基金持仓数据服务"""

    @staticmethod
    def get_holdings_by_fund_code(db: Session, fund_code: str, skip: int = 0, limit: int = 100) -> tuple:
        """根据基金代码获取持仓信息"""
        fund = db.query(Fund).filter(Fund.fund_code == fund_code).first()

        if not fund:
            return 0, None, []

        total = db.query(func.count(FundHolding.id)).filter(FundHolding.fund_code == fund_code).scalar()
        holdings = db.query(FundHolding).filter(FundHolding.fund_code == fund_code).offset(skip).limit(limit).all()

        return total, fund, holdings

    @staticmethod
    def clear_fund_holdings(db: Session, fund_code: str):
        """清除基金的持仓数据"""
        db.query(FundHolding).filter(FundHolding.fund_code == fund_code).delete()
        db.commit()

    @staticmethod
    def create_holdings(db: Session, holdings_data: List[dict]) -> int:
        """批量创建持仓记录"""
        count = 0
        for holding_data in holdings_data:
            try:
                holding = FundHolding(**holding_data)
                db.add(holding)
                count += 1
            except Exception as e:
                logger.error(f"创建持仓记录失败: {str(e)}")

        db.commit()
        return count

    @staticmethod
    def sync_holdings_for_fund(db: Session, fund_code: str) -> int:
        """同步指定基金的持仓信息"""
        logger.info(f"开始同步基金 {fund_code} 的持仓信息...")

        # 清除旧数据
        FundHoldingService.clear_fund_holdings(db, fund_code)

        # 获取新数据
        holdings_data = fund_data_fetcher.fetch_fund_holdings(fund_code)

        if not holdings_data:
            logger.warning(f"基金 {fund_code} 没有获取到持仓数据")
            return 0

        # 创建新记录
        count = FundHoldingService.create_holdings(db, holdings_data)
        logger.info(f"基金 {fund_code} 成功同步 {count} 条持仓记录")

        return count

    @staticmethod
    def sync_all_holdings(db: Session) -> int:
        """同步所有基金的持仓信息"""
        logger.info("开始同步所有基金的持仓信息...")

        funds = db.query(Fund).all()
        total_count = 0

        for fund in funds:
            try:
                count = FundHoldingService.sync_holdings_for_fund(db, fund.fund_code)
                total_count += count
            except Exception as e:
                logger.error(f"同步基金 {fund.fund_code} 持仓失败: {str(e)}")

        logger.info(f"总共同步 {total_count} 条持仓记录")
        return total_count
