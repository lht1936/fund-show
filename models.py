from sqlalchemy import Column, String, Date, Numeric, DateTime, Integer, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime


class Fund(Base):
    __tablename__ = "funds"

    id = Column(Integer, primary_key=True, index=True)
    fund_code = Column(String(20), unique=True, index=True, nullable=False, comment="基金代码")
    fund_name = Column(String(200), nullable=False, comment="基金名称")
    fund_type = Column(String(50), comment="基金类型")
    nav = Column(Numeric(10, 4), comment="单位净值")
    acc_nav = Column(Numeric(10, 4), comment="累计净值")
    nav_date = Column(Date, comment="净值日期")
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    create_time = Column(DateTime, default=datetime.now, comment="创建时间")

    # 关联持仓信息
    holdings = relationship("FundHolding", back_populates="fund", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Fund(fund_code='{self.fund_code}', fund_name='{self.fund_name}')>"


class FundHolding(Base):
    __tablename__ = "fund_holdings"

    id = Column(Integer, primary_key=True, index=True)
    fund_code = Column(String(20), ForeignKey("funds.fund_code"), nullable=False, comment="基金代码")
    stock_code = Column(String(20), nullable=False, comment="股票代码")
    stock_name = Column(String(100), nullable=False, comment="股票名称")
    hold_ratio = Column(Numeric(5, 2), comment="持仓比例(%)")
    hold_num = Column(Numeric(15, 2), comment="持股数量(万股)")
    hold_value = Column(Numeric(15, 2), comment="持仓市值(万元)")
    report_date = Column(Date, comment="报告期")
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    create_time = Column(DateTime, default=datetime.now, comment="创建时间")

    # 关联基金
    fund = relationship("Fund", back_populates="holdings")

    def __repr__(self):
        return f"<FundHolding(fund_code='{self.fund_code}', stock_name='{self.stock_name}')>"
