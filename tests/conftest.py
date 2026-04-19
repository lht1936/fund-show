import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app
from fastapi.testclient import TestClient


# 使用内存数据库进行测试
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="function")
def db_session():
    """创建测试数据库会话"""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # 创建表
    Base.metadata.create_all(bind=engine)

    # 创建会话
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        # 清理表
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """创建测试客户端"""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_fund_data():
    """示例基金数据"""
    return {
        "fund_code": "000934",
        "fund_name": "国富大中华精选混合(QDII)",
        "fund_type": "QDII",
        "nav": 1.2345,
        "acc_nav": 1.5678,
    }


@pytest.fixture
def sample_holding_data():
    """示例持仓数据"""
    return {
        "fund_code": "000934",
        "stock_code": "00700",
        "stock_name": "腾讯控股",
        "hold_ratio": 8.50,
        "hold_num": 150.50,
        "hold_value": 45000.00,
    }
