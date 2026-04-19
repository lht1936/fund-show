import pytest
from fastapi.testclient import TestClient


class TestFundAPI:
    """测试基金API接口"""

    def test_root_endpoint(self, client):
        """测试根路径"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data

    def test_health_check(self, client):
        """测试健康检查"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_get_funds_empty(self, client):
        """测试获取空基金列表"""
        response = client.get("/api/v1/funds")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_funds_with_data(self, client, db_session):
        """测试获取基金列表（有数据）"""
        from models import Fund

        fund = Fund(
            fund_code="000934",
            fund_name="国富大中华精选混合(QDII)",
            fund_type="QDII"
        )
        db_session.add(fund)
        db_session.commit()

        response = client.get("/api/v1/funds")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["fund_code"] == "000934"

    def test_get_fund_holdings_not_found(self, client):
        """测试获取不存在基金的持仓"""
        response = client.get("/api/v1/funds/999999/holdings")
        assert response.status_code == 404

    def test_get_fund_holdings_with_data(self, client, db_session):
        """测试获取基金持仓（有数据）"""
        from models import Fund, FundHolding

        fund = Fund(
            fund_code="000934",
            fund_name="国富大中华精选混合(QDII)",
            fund_type="QDII"
        )
        db_session.add(fund)
        db_session.commit()

        holding = FundHolding(
            fund_code="000934",
            stock_code="00700",
            stock_name="腾讯控股",
        )
        db_session.add(holding)
        db_session.commit()

        response = client.get("/api/v1/funds/000934/holdings")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["stock_name"] == "腾讯控股"

    def test_update_funds_endpoint(self, client):
        """测试手动同步基金列表接口"""
        response = client.post("/api/v1/update?update_type=funds")
        assert response.status_code in [200, 500]

    def test_update_holdings_fund_not_found(self, client):
        """测试同步不存在基金的持仓"""
        response = client.post("/api/v1/update?update_type=holdings&fund_code=999999")
        assert response.status_code == 404


class TestAPIValidation:
    """测试API参数验证"""

    def test_get_funds_invalid_skip(self, client):
        """测试无效的skip参数"""
        response = client.get("/api/v1/funds?skip=-1")
        assert response.status_code == 422

    def test_get_funds_invalid_limit(self, client):
        """测试无效的limit参数"""
        response = client.get("/api/v1/funds?limit=0")
        assert response.status_code == 422

        response = client.get("/api/v1/funds?limit=1001")
        assert response.status_code == 422
