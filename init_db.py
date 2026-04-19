#!/usr/bin/env python3
"""
数据库初始化脚本
用于首次部署时创建数据库表结构
"""
from database import engine, Base

# 必须导入所有模型类，这样Base才能知道要创建哪些表
from models import Fund, FundHolding

import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_database():
    """初始化数据库"""
    logger.info("开始初始化数据库...")

    try:
        # 创建所有表
        Base.metadata.create_all(bind=engine)
        logger.info("数据库表创建成功！")

        # 显示创建的表
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        logger.info(f"已创建的表: {tables}")

    except Exception as e:
        logger.error(f"数据库初始化失败: {str(e)}")
        raise


if __name__ == "__main__":
    init_database()
