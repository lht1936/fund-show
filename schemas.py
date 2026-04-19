from pydantic import BaseModel, ConfigDict
from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional


class FundBase(BaseModel):
    fund_code: str
    fund_name: str
    fund_type: Optional[str] = None
    nav: Optional[Decimal] = None
    acc_nav: Optional[Decimal] = None
    nav_date: Optional[date] = None


class FundCreate(FundBase):
    pass


class FundResponse(FundBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    update_time: datetime
    create_time: datetime


class FundHoldingBase(BaseModel):
    fund_code: str
    stock_code: str
    stock_name: str
    hold_ratio: Optional[Decimal] = None
    hold_num: Optional[Decimal] = None
    hold_value: Optional[Decimal] = None
    report_date: Optional[date] = None


class FundHoldingCreate(FundHoldingBase):
    pass


class FundHoldingResponse(FundHoldingBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    update_time: datetime
    create_time: datetime


class FundWithHoldings(FundResponse):
    holdings: List[FundHoldingResponse] = []


class FundListResponse(BaseModel):
    total: int
    items: List[FundResponse]


class FundHoldingListResponse(BaseModel):
    total: int
    fund_code: str
    fund_name: Optional[str] = None
    items: List[FundHoldingResponse]
