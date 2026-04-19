# 基金数据服务API

基于akshare获取海外投资基金净值和持仓信息，存储到PostgreSQL数据库中，并通过RESTful接口对外提供服务。

## 技术栈

- Python 3.9+
- FastAPI
- SQLAlchemy
- PostgreSQL
- APScheduler
- akshare

## 项目结构

```
fund-show/
├── main.py              # FastAPI应用入口
├── config.py            # 配置文件
├── database.py          # 数据库连接
├── models.py            # 数据库模型
├── schemas.py           # Pydantic数据模型
├── routers.py           # API路由
├── services.py          # 业务逻辑层
├── data_fetcher.py      # akshare数据获取
├── scheduler.py         # 定时任务
├── init_db.py           # 数据库初始化脚本
├── requirements.txt     # 依赖包
├── pytest.ini          # pytest配置
├── .env                 # 环境变量
└── tests/               # 测试目录
    ├── conftest.py      # 测试配置
    ├── test_data_fetcher.py
    ├── test_services.py
    ├── test_api.py
    └── test_integration.py
```

## 安装和运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置数据库

修改 `.env` 文件中的数据库连接字符串：

```
DATABASE_URL=postgresql://username:password@localhost:5432/fund_db
```

### 3. 初始化数据库

```bash
python init_db.py
```

### 4. 启动服务

```bash
python main.py
```

或者使用uvicorn：

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## API接口

### 1. 获取基金信息列表

```
GET /api/v1/funds
```

参数：
- `skip`: 跳过记录数（默认0）
- `limit`: 返回记录数（默认100，最大1000）

示例：
```bash
curl "http://localhost:8000/api/v1/funds?skip=0&limit=10"
```

响应：
```json
{
  "total": 150,
  "items": [
    {
      "id": 1,
      "fund_code": "000934",
      "fund_name": "国富大中华精选混合(QDII)",
      "fund_type": "QDII",
      "nav": "1.2345",
      "acc_nav": "1.5678",
      "nav_date": "2024-01-15",
      "update_time": "2024-01-15T10:30:00",
      "create_time": "2024-01-01T00:00:00"
    }
  ]
}
```

### 2. 获取基金持仓信息

```
GET /api/v1/funds/{fund_code}/holdings
```

参数：
- `fund_code`: 基金代码（路径参数）
- `skip`: 跳过记录数（默认0）
- `limit`: 返回记录数（默认100，最大1000）

示例：
```bash
curl "http://localhost:8000/api/v1/funds/000934/holdings"
```

响应：
```json
{
  "total": 20,
  "fund_code": "000934",
  "fund_name": "国富大中华精选混合(QDII)",
  "items": [
    {
      "id": 1,
      "fund_code": "000934",
      "stock_code": "00700",
      "stock_name": "腾讯控股",
      "hold_ratio": "8.50",
      "hold_num": "150.50",
      "hold_value": "45000.00",
      "report_date": "2023-12-31",
      "update_time": "2024-01-15T10:30:00",
      "create_time": "2024-01-01T00:00:00"
    }
  ]
}
```

### 3. 手动同步接口

#### 同步基金列表
```
POST /api/v1/sync/funds
```

#### 同步指定基金持仓
```
POST /api/v1/sync/holdings/{fund_code}
```

#### 同步所有基金持仓
```
POST /api/v1/sync/holdings
```

## 定时任务

系统配置了每天凌晨4点自动更新基金数据和持仓信息。

定时任务配置在 `scheduler.py` 中，使用APScheduler实现。

## 数据说明

### 海外投资基金筛选

系统通过以下关键词识别海外投资基金：
- QDII
- 全球
- 海外
- 美国、纳斯达克、标普
- 港股、香港
- 欧洲、日本、越南、印度、德国、英国
- 新兴市场

### 数据模型

**基金信息表 (funds)**
- fund_code: 基金代码
- fund_name: 基金名称
- fund_type: 基金类型
- nav: 单位净值
- acc_nav: 累计净值
- nav_date: 净值日期

**基金持仓表 (fund_holdings)**
- fund_code: 基金代码
- stock_code: 股票代码
- stock_name: 股票名称
- hold_ratio: 持仓比例(%)
- hold_num: 持股数量(万股)
- hold_value: 持仓市值(万元)
- report_date: 报告期

## API文档

启动服务后，可以访问以下地址查看自动生成的API文档：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 测试

项目包含完整的测试套件，包括单元测试和集成测试。

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_data_fetcher.py
pytest tests/test_services.py
pytest tests/test_api.py
pytest tests/test_integration.py

# 运行特定测试类
pytest tests/test_api.py::TestFundAPI

# 显示详细输出
pytest -v

# 显示测试覆盖率
pytest --cov=. --cov-report=html
```

### 测试结构

```
tests/
├── conftest.py              # 测试配置和fixtures
├── test_data_fetcher.py     # 数据获取模块测试
├── test_services.py         # 服务层测试
├── test_api.py             # API接口测试
└── test_integration.py      # 集成测试
```

### 测试覆盖范围

1. **单元测试**
   - 海外基金识别逻辑
   - 数据获取模块（带Mock）
   - 服务层业务逻辑
   - 数据库操作

2. **集成测试**
   - API端到端测试
   - 数据同步流程
   - 调度器任务
   - 错误处理
