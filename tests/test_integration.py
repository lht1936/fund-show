import pytest
from unittest.mock import patch, MagicMock
import pandas as pd
from decimal import Decimal


class TestDataSyncIntegration:
    """测试数据同步集成"""

    @patch('data_fetcher.ak.fund_open_fund_daily_em')
    @patch('data_fetcher.ak.fund_open_fund_info_em')
    def test_full_fund_sync_flow(self, mock_fund_info, mock_fund_daily, db_session):
        """测试完整的基金同步流程"""
        from services import FundService

        # Mock基金列表数据
        mock_fund_daily.return_value = pd.DataFrame({
            '基金代码': ['000934', '000041'],
            '基金简称': ['国富大中华精选混合(QDII)', '华夏全球精选股票']
        })

        # Mock净值数据
        mock_fund_info.return_value = pd.DataFrame({
            '净值日期': ['2024-01-15'],
            '单位净值': [1.2345]
        })

        # 执行同步
        count = FundService.sync_funds_from_akshare(db_session)

        assert count == 2

        # 验证数据已写入数据库
        from models import Fund
        funds = db_session.query(Fund).all()
        assert len(funds) == 2
        assert funds[0].fund_code in ['000934', '000041']

    @patch('data_fetcher.ak.fund_portfolio_hold_em')
    def test_full_holding_sync_flow(self, mock_holdings, db_session):
        """测试完整的持仓同步流程"""
        from services import FundService, FundHoldingService
        from models import Fund

        # 先创建基金
        fund = Fund(
            fund_code="000934",
            fund_name="国富大中华精选混合(QDII)",
            fund_type="QDII"
        )
        db_session.add(fund)
        db_session.commit()

        # Mock持仓数据
        mock_holdings.return_value = pd.DataFrame({
            '股票代码': ['00700', '09988'],
            '股票名称': ['腾讯控股', '阿里巴巴'],
            '占净值比例': ['8.50%', '7.20%'],
            '持股数': [1000000, 2000000],
            '持仓市值': [50000000, 40000000],
            '报告期': ['2023-12-31', '2023-12-31']
        })

        # 执行同步
        count = FundHoldingService.sync_holdings_for_fund(db_session, "000934")

        assert count == 2

        # 验证数据
        from models import FundHolding
        holdings = db_session.query(FundHolding).filter(
            FundHolding.fund_code == "000934"
        ).all()
        assert len(holdings) == 2


class TestSchedulerIntegration:
    """测试调度器集成"""

    def test_scheduler_setup(self):
        """测试调度器配置"""
        from scheduler import FundDataScheduler

        scheduler = FundDataScheduler()

        # 验证任务已添加
        jobs = scheduler.scheduler.get_jobs()
        assert len(jobs) == 1

        job = jobs[0]
        assert job.id == 'daily_fund_update'
        assert job.name == '每日基金数据更新'

    @patch('services.FundService.sync_funds_from_akshare')
    @patch('services.FundHoldingService.sync_all_holdings')
    def test_scheduler_job_execution(self, mock_sync_holdings, mock_sync_funds, db_session):
        """测试调度器任务执行"""
        from scheduler import FundDataScheduler

        mock_sync_funds.return_value = 10
        mock_sync_holdings.return_value = 100

        scheduler = FundDataScheduler()

        # 手动触发任务
        scheduler._daily_update_job()

        # 验证方法被调用
        mock_sync_funds.assert_called_once()
        mock_sync_holdings.assert_called_once()


class TestEndToEndAPI:
    """端到端API测试"""

    @patch('data_fetcher.ak.fund_open_fund_daily_em')
    @patch('data_fetcher.ak.fund_open_fund_info_em')
    def test_complete_api_workflow(self, mock_fund_info, mock_fund_daily, client, db_session):
        """测试完整的API工作流程"""
        from models import Fund, FundHolding

        # 1. 初始状态 - 无数据
        response = client.get("/api/v1/funds")
        assert response.json()["total"] == 0

        # 2. Mock并同步基金数据
        mock_fund_daily.return_value = pd.DataFrame({
            '基金代码': ['000934'],
            '基金简称': ['国富大中华精选混合(QDII)']
        })
        mock_fund_info.return_value = pd.DataFrame({
            '净值日期': ['2024-01-15'],
            '单位净值': [1.2345]
        })

        response = client.post("/api/v1/sync/funds")
        assert response.status_code == 200

        # 3. 验证基金列表
        response = client.get("/api/v1/funds")
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["fund_code"] == "000934"

        # 4. 验证持仓查询（此时应该没有持仓）
        response = client.get("/api/v1/funds/000934/holdings")
        data = response.json()
        assert data["total"] == 0

    def test_fund_with_holdings_workflow(self, client, db_session):
        """测试带持仓的基金工作流程"""
        from models import Fund, FundHolding
        from decimal import Decimal

        # 1. 创建基金
        fund = Fund(
            fund_code="000001",
            fund_name="测试基金",
            fund_type="QDII",
            nav=Decimal("1.5000")
        )
        db_session.add(fund)

        # 2. 创建持仓
        for i in range(3):
            holding = FundHolding(
                fund_code="000001",
                stock_code=f"0000{i}",
                stock_name=f"股票{i}",
                hold_ratio=Decimal("5.00") + i
            )
            db_session.add(holding)

        db_session.commit()

        # 3. 查询基金列表
        response = client.get("/api/v1/funds")
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["nav"] == "1.5000"

        # 4. 查询持仓
        response = client.get("/api/v1/funds/000001/holdings")
        data = response.json()
        assert data["total"] == 3
        assert len(data["items"]) == 3
        assert data["fund_name"] == "测试基金"

        # 5. 验证持仓数据
        holdings = data["items"]
        stock_names = [h["stock_name"] for h in holdings]
        assert "股票0" in stock_names
        assert "股票1" in stock_names
        assert "股票2" in stock_names


class TestErrorHandling:
    """测试错误处理"""

    @patch('data_fetcher.ak.fund_open_fund_daily_em')
    def test_sync_funds_api_error(self, mock_fund_daily, client):
        """测试同步基金时API错误"""
        mock_fund_daily.side_effect = Exception("Network Error")

        response = client.post("/api/v1/sync/funds")
        assert response.status_code == 500
        assert "同步失败" in response.json()["detail"]

    @patch('data_fetcher.ak.fund_portfolio_hold_em')
    def test_sync_holdings_api_error(self, mock_holdings, client, db_session):
        """测试同步持仓时API错误"""
        from models import Fund

        # 创建基金
        fund = Fund(
            fund_code="000001",
            fund_name="测试基金",
            fund_type="QDII"
        )
        db_session.add(fund)
        db_session.commit()

        mock_holdings.side_effect = Exception("API Error")

        response = client.post("/api/v1/sync/holdings/000001")
        assert response.status_code == 500
