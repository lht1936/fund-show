import akshare as ak
import pandas as pd
from typing import List, Dict, Optional
from decimal import Decimal
from datetime import datetime, date
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FundDataFetcher:
    """基金数据获取器 - 专注于海外投资基金"""

    # 海外投资基金关键词
    OVERSEAS_FUND_KEYWORDS = [
        "QDII", "全球", "海外", "美国", "纳斯达克", "标普", "港股", "香港",
        "欧洲", "日本", "越南", "印度", "德国", "英国", "新兴市场"
    ]

    @staticmethod
    def is_overseas_fund(fund_name: str) -> bool:
        """判断是否为海外投资基金"""
        if not fund_name:
            return False
        fund_name_upper = fund_name.upper()
        return any(keyword.upper() in fund_name_upper for keyword in FundDataFetcher.OVERSEAS_FUND_KEYWORDS)

    @staticmethod
    def fetch_overseas_fund_list() -> List[Dict]:
        """获取海外投资基金列表"""
        logger.info("开始获取海外投资基金列表...")

        try:
            # 获取所有开放式基金列表
            fund_open_df = ak.fund_open_fund_daily_em()

            # 筛选海外投资基金
            overseas_funds = []
            for _, row in fund_open_df.iterrows():
                fund_name = str(row.get('基金简称', ''))
                fund_code = str(row.get('基金代码', ''))

                if FundDataFetcher.is_overseas_fund(fund_name):
                    overseas_funds.append({
                        'fund_code': fund_code,
                        'fund_name': fund_name,
                        'fund_type': 'QDII' if 'QDII' in fund_name.upper() else '海外投资',
                        'nav': None,
                        'acc_nav': None,
                        'nav_date': None
                    })

            logger.info(f"获取到 {len(overseas_funds)} 只海外投资基金")
            return overseas_funds

        except Exception as e:
            logger.error(f"获取基金列表失败: {str(e)}")
            return []

    @staticmethod
    def fetch_fund_nav(fund_code: str) -> Optional[Dict]:
        """获取基金净值信息"""
        try:
            # 获取基金历史净值
            nav_df = ak.fund_open_fund_info_em(fund=fund_code, indicator="单位净值走势")

            if nav_df is None or nav_df.empty:
                return None

            # 获取最新净值
            latest = nav_df.iloc[-1]

            nav_date = None
            if '净值日期' in latest:
                nav_date = pd.to_datetime(latest['净值日期']).date()
            elif 'x' in latest:
                nav_date = pd.to_datetime(latest['x']).date()

            nav = None
            if '单位净值' in latest:
                nav = Decimal(str(latest['单位净值']))
            elif 'y' in latest:
                nav = Decimal(str(latest['y']))

            return {
                'nav': nav,
                'nav_date': nav_date
            }

        except Exception as e:
            logger.error(f"获取基金 {fund_code} 净值失败: {str(e)}")
            return None

    @staticmethod
    def fetch_fund_holdings(fund_code: str) -> List[Dict]:
        """获取基金持仓信息"""
        logger.info(f"开始获取基金 {fund_code} 持仓信息...")

        try:
            # 获取基金持仓数据
            holding_df = ak.fund_portfolio_hold_em(symbol=fund_code)

            if holding_df is None or holding_df.empty:
                logger.warning(f"基金 {fund_code} 暂无持仓数据")
                return []

            holdings = []
            for _, row in holding_df.iterrows():
                try:
                    report_date = None
                    if '报告期' in row:
                        report_date = pd.to_datetime(row['报告期']).date()

                    hold_ratio = None
                    if '占净值比例' in row:
                        hold_ratio = Decimal(str(row['占净值比例']).replace('%', ''))

                    hold_num = None
                    if '持股数' in row:
                        hold_num = Decimal(str(row['持股数'])) / 10000  # 转换为万股

                    hold_value = None
                    if '持仓市值' in row:
                        hold_value = Decimal(str(row['持仓市值'])) / 10000  # 转换为万元

                    holdings.append({
                        'fund_code': fund_code,
                        'stock_code': str(row.get('股票代码', '')),
                        'stock_name': str(row.get('股票名称', '')),
                        'hold_ratio': hold_ratio,
                        'hold_num': hold_num,
                        'hold_value': hold_value,
                        'report_date': report_date
                    })
                except Exception as e:
                    logger.warning(f"解析持仓数据失败: {str(e)}")
                    continue

            logger.info(f"基金 {fund_code} 获取到 {len(holdings)} 条持仓记录")
            return holdings

        except Exception as e:
            logger.error(f"获取基金 {fund_code} 持仓信息失败: {str(e)}")
            return []

    @staticmethod
    def fetch_all_overseas_funds_with_nav() -> List[Dict]:
        """获取所有海外投资基金及其净值信息"""
        funds = FundDataFetcher.fetch_overseas_fund_list()

        for fund in funds:
            try:
                nav_info = FundDataFetcher.fetch_fund_nav(fund['fund_code'])
                if nav_info:
                    fund['nav'] = nav_info.get('nav')
                    fund['nav_date'] = nav_info.get('nav_date')
            except Exception as e:
                logger.error(f"获取基金 {fund['fund_code']} 净值失败: {str(e)}")

        return funds


# 全局数据获取器实例
fund_data_fetcher = FundDataFetcher()
