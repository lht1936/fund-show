import pytest
from decimal import Decimal
from datetime import date, datetime

from services import FundService, FundHoldingService
from models import Fund, FundHolding


class TestFundService:
    """测试基金服务"""

    def test_get_fund_by_code(self, db_session, sample_fund_data):
        """测试根据代码获取基金"""
        # 创建测试基金
        fund = Fund(**sample_fund_data)
        db_session.add(fund)
        db_session.commit()

        # 查询
        result = FundService.get_fund_by_code(db_session, "000934")

        assert result is not None
        assert result.fund_code == "000934"
        assert result.fund_name == "国富大中华精选混合(QDII)"

    def test_get_fund_by_code_not_found(self, db_session):
        """测试获取不存在的基金"""
        result = FundService.get_fund_by_code(db_session, "999999")
        assert result is None

    def test_get_funds(self, db_session):
        """测试获取基金列表"""
        # 创建多个基金
        for i in range(5):
            fund = Fund(
                fund_code=f"00000{i}",
                fund_name=f"测试基金{i}",
                fund_type="QDII"
            )
            db_session.add(fund)
        db_session.commit()

        total, funds = FundService.get_funds(db_session, skip=0, limit=3)

        assert total == 5
        assert len(funds) == 3

    def test_create_or_update_fund_create(self, db_session):
        """测试创建新基金"""
        fund_data = {
            "fund_code": "000001",
            "fund_name": "测试基金",
            "fund_type": "QDII",
            "nav": Decimal("1.2345")
        }

        result = FundService.create_or_update_fund(db_session, fund_data)

        assert result.fund_code == "000001"
        assert result.fund_name == "测试基金"
        assert result.nav == Decimal("1.2345")

    def test_create_or_update_fund_update(self, db_session, sample_fund_data):
        """测试更新现有基金"""
        # 先创建基金
        fund = Fund(**sample_fund_data)
        db_session.add(fund)
        db_session.commit()

        # 更新数据
        update_data = {
            "fund_code": "000934",
            "fund_name": "更新后的基金名称",
            "nav": Decimal("2.0000")
        }

        result = FundService.create_or_update_fund(db_session, update_data)

        assert result.fund_name == "更新后的基金名称"
        assert result.nav == Decimal("2.0000")


class TestFundHoldingService:
    """测试持仓服务"""

    def test_get_holdings_by_fund_code(self, db_session, sample_fund_data, sample_holding_data):
        """测试获取持仓信息"""
        # 创建基金
        fund = Fund(**sample_fund_data)
        db_session.add(fund)
        db_session.commit()

        # 创建持仓
        holding = FundHolding(**sample_holding_data)
        db_session.add(holding)
        db_session.commit()

        total, result_fund, holdings = FundHoldingService.get_holdings_by_fund_code(
            db_session, "000934", skip=0, limit=10
        )

        assert total == 1
        assert result_fund is not None
        assert result_fund.fund_code == "000934"
        assert len(holdings) == 1
        assert holdings[0].stock_name == "腾讯控股"

    def test_get_holdings_by_fund_code_not_found(self, db_session):
        """测试获取不存在基金的持仓"""
        total, fund, holdings = FundHoldingService.get_holdings_by_fund_code(
            db_session, "999999", skip=0, limit=10
        )

        assert total == 0
        assert fund is None
        assert holdings == []

    def test_clear_fund_holdings(self, db_session, sample_fund_data, sample_holding_data):
        """测试清除基金持仓"""
        # 创建基金和持仓
        fund = Fund(**sample_fund_data)
        db_session.add(fund)

        holding = FundHolding(**sample_holding_data)
        db_session.add(holding)
        db_session.commit()

        # 清除持仓
        FundHoldingService.clear_fund_holdings(db_session, "000934")

        # 验证
        remaining = db_session.query(FundHolding).filter(
            FundHolding.fund_code == "000934"
        ).count()
        assert remaining == 0

    def test_create_holdings(self, db_session, sample_fund_data):
        """测试批量创建持仓"""
        # 创建基金
        fund = Fund(**sample_fund_data)
        db_session.add(fund)
        db_session.commit()

        holdings_data = [
            {
                "fund_code": "000934",
                "stock_code": "00700",
                "stock_name": "腾讯控股",
                "hold_ratio": Decimal("8.50")
            },
            {
                "fund_code": "000934",
                "stock_code": "09988",
                "stock_name": "阿里巴巴",
                "hold_ratio": Decimal("7.20")
            }
        ]

        count = FundHoldingService.create_holdings(db_session, holdings_data)

        assert count == 2

        # 验证数据
        holdings = db_session.query(FundHolding).filter(
            FundHolding.fund_code == "000934"
        ).all()
        assert len(holdings) == 2
