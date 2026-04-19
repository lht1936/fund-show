import pytest
from unittest.mock import patch, MagicMock
from decimal import Decimal
from datetime import date
import pandas as pd

from data_fetcher import FundDataFetcher


class TestFundDataFetcher:
    """测试数据获取模块"""

    def test_is_overseas_fund_with_qdii(self):
        """测试QDII基金识别"""
        assert FundDataFetcher.is_overseas_fund("国富大中华精选混合(QDII)") is True
        assert FundDataFetcher.is_overseas_fund("华夏全球精选股票(QDII)") is True

    def test_is_overseas_fund_with_global_keywords(self):
        """测试全球关键词识别"""
        assert FundDataFetcher.is_overseas_fund("易方达全球成长基金") is True
        assert FundDataFetcher.is_overseas_fund("嘉实海外中国股票") is True

    def test_is_overseas_fund_with_region_keywords(self):
        """测试地区关键词识别"""
        assert FundDataFetcher.is_overseas_fund("纳斯达克100指数基金") is True
        assert FundDataFetcher.is_overseas_fund("标普500ETF") is True
        assert FundDataFetcher.is_overseas_fund("港股通精选基金") is True
        assert FundDataFetcher.is_overseas_fund("香港大盘指数") is True

    def test_is_not_overseas_fund(self):
        """测试非海外基金识别"""
        assert FundDataFetcher.is_overseas_fund("易方达消费行业股票") is False
        assert FundDataFetcher.is_overseas_fund("华夏沪深300ETF") is False
        assert FundDataFetcher.is_overseas_fund("") is False
        assert FundDataFetcher.is_overseas_fund(None) is False

    @patch('data_fetcher.ak.fund_open_fund_daily_em')
    def test_fetch_overseas_fund_list(self, mock_fund_daily):
        """测试获取海外基金列表"""
        # 模拟数据
        mock_data = pd.DataFrame({
            '基金代码': ['000934', '000041', '110022'],
            '基金简称': ['国富大中华精选混合(QDII)', '华夏全球精选股票', '易方达消费行业股票']
        })
        mock_fund_daily.return_value = mock_data

        result = FundDataFetcher.fetch_overseas_fund_list()

        assert len(result) == 2  # 只有前两个是海外基金
        assert result[0]['fund_code'] == '000934'
        assert result[0]['fund_name'] == '国富大中华精选混合(QDII)'
        assert result[1]['fund_code'] == '000041'
        assert result[1]['fund_name'] == '华夏全球精选股票'

    @patch('data_fetcher.ak.fund_open_fund_daily_em')
    def test_fetch_overseas_fund_list_empty(self, mock_fund_daily):
        """测试获取空基金列表"""
        mock_data = pd.DataFrame({
            '基金代码': [],
            '基金简称': []
        })
        mock_fund_daily.return_value = mock_data

        result = FundDataFetcher.fetch_overseas_fund_list()

        assert result == []

    @patch('data_fetcher.ak.fund_open_fund_info_em')
    def test_fetch_fund_nav_success(self, mock_fund_info):
        """测试获取基金净值成功"""
        mock_data = pd.DataFrame({
            '净值日期': ['2024-01-15', '2024-01-16'],
            '单位净值': [1.2345, 1.2456]
        })
        mock_fund_info.return_value = mock_data

        result = FundDataFetcher.fetch_fund_nav('000934')

        assert result is not None
        assert result['nav'] == Decimal('1.2456')
        assert result['nav_date'] == date(2024, 1, 16)

    @patch('data_fetcher.ak.fund_open_fund_info_em')
    def test_fetch_fund_nav_empty(self, mock_fund_info):
        """测试获取基金净值空数据"""
        mock_fund_info.return_value = pd.DataFrame()

        result = FundDataFetcher.fetch_fund_nav('000934')

        assert result is None

    @patch('data_fetcher.ak.fund_portfolio_hold_em')
    def test_fetch_fund_holdings_success(self, mock_holdings):
        """测试获取基金持仓成功"""
        mock_data = pd.DataFrame({
            '股票代码': ['00700', '09988'],
            '股票名称': ['腾讯控股', '阿里巴巴'],
            '占净值比例': ['8.50%', '7.20%'],
            '持股数': [1000000, 2000000],
            '持仓市值': [50000000, 40000000],
            '报告期': ['2023-12-31', '2023-12-31']
        })
        mock_holdings.return_value = mock_data

        result = FundDataFetcher.fetch_fund_holdings('000934')

        assert len(result) == 2
        assert result[0]['fund_code'] == '000934'
        assert result[0]['stock_code'] == '00700'
        assert result[0]['stock_name'] == '腾讯控股'
        assert result[0]['hold_ratio'] == Decimal('8.50')

    @patch('data_fetcher.ak.fund_portfolio_hold_em')
    def test_fetch_fund_holdings_empty(self, mock_holdings):
        """测试获取基金持仓空数据"""
        mock_holdings.return_value = pd.DataFrame()

        result = FundDataFetcher.fetch_fund_holdings('000934')

        assert result == []

    @patch('data_fetcher.ak.fund_portfolio_hold_em')
    def test_fetch_fund_holdings_exception(self, mock_holdings):
        """测试获取基金持仓异常"""
        mock_holdings.side_effect = Exception("API Error")

        result = FundDataFetcher.fetch_fund_holdings('000934')

        assert result == []
