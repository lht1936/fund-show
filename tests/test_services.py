import pytest
from datetime import datetime

from services import FundService
from models import Fund, FundHolding


class TestFundService:
    """测试基金服务"""

    def test_get_fund_by_code(self, db_session, sample_fund_data):
        """测试根据代码获取基金"""
        fund = Fund(**sample_fund_data)
        db_session.add(fund)
        db_session.commit()

        service = FundService(db_session)
        result = service.get_fund_by_code("000934")

        assert result is not None
        assert result.fund_code == "000934"

    def test_get_fund_by_code_not_found(self, db_session):
        """测试获取不存在的基金"""
        service = FundService(db_session)
        result = service.get_fund_by_code("999999")
        assert result is None

    def test_get_funds(self, db_session):
        """测试获取基金列表"""
        for i in range(5):
            fund = Fund(
                fund_code=f"00000{i}",
                fund_name=f"测试基金{i}",
                fund_type="QDII"
            )
            db_session.add(fund)
        db_session.commit()

        service = FundService(db_session)
        funds = service.get_funds(skip=0, limit=3)

        assert len(funds) == 3

    def test_create_fund(self, db_session):
        """测试创建新基金"""
        service = FundService(db_session)
        fund_data = {
            "fund_code": "000001",
            "fund_name": "测试基金",
            "fund_type": "QDII",
        }

        result = service.create_fund(fund_data)

        assert result.fund_code == "000001"
        assert result.fund_name == "测试基金"

    def test_update_fund_nav(self, db_session, sample_fund_data):
        """测试更新基金净值"""
        fund = Fund(**sample_fund_data)
        db_session.add(fund)
        db_session.commit()

        service = FundService(db_session)
        nav_data = {"nav": 1.5, "nav_date": "2024-01-15"}
        result = service.update_fund_nav("000934", nav_data)

        assert result is True

        updated_fund = service.get_fund_by_code("000934")
        assert updated_fund.nav == 1.5
