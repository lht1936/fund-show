from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from schemas import (
    FundResponse, FundListResponse,
    FundHoldingResponse, FundHoldingListResponse
)
from services import FundService, FundHoldingService

router = APIRouter()


@router.get("/funds", response_model=FundListResponse, summary="获取基金信息列表")
async def get_funds(
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回记录数"),
    db: Session = Depends(get_db)
):
    """
    获取海外投资基金信息列表

    - **skip**: 跳过的记录数，用于分页
    - **limit**: 返回的记录数，默认100条，最大1000条
    """
    total, funds = FundService.get_funds(db, skip=skip, limit=limit)

    return FundListResponse(
        total=total,
        items=[FundResponse.model_validate(fund) for fund in funds]
    )


@router.get("/funds/{fund_code}/holdings", response_model=FundHoldingListResponse, summary="获取基金持仓信息")
async def get_fund_holdings(
    fund_code: str,
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回记录数"),
    db: Session = Depends(get_db)
):
    """
    获取指定基金的持仓信息

    - **fund_code**: 基金代码
    - **skip**: 跳过的记录数，用于分页
    - **limit**: 返回的记录数，默认100条，最大1000条
    """
    total, fund, holdings = FundHoldingService.get_holdings_by_fund_code(
        db, fund_code=fund_code, skip=skip, limit=limit
    )

    if not fund:
        raise HTTPException(status_code=404, detail=f"基金 {fund_code} 不存在")

    return FundHoldingListResponse(
        total=total,
        fund_code=fund_code,
        fund_name=fund.fund_name,
        items=[FundHoldingResponse.model_validate(holding) for holding in holdings]
    )


@router.post("/sync/funds", summary="手动同步基金列表")
async def sync_funds(db: Session = Depends(get_db)):
    """
    手动触发基金列表同步
    从akshare获取最新的海外投资基金列表
    """
    try:
        count = FundService.sync_funds_from_akshare(db)
        return {"message": f"成功同步 {count} 只基金", "count": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"同步失败: {str(e)}")


@router.post("/sync/holdings/{fund_code}", summary="手动同步指定基金持仓")
async def sync_fund_holdings(fund_code: str, db: Session = Depends(get_db)):
    """
    手动触发指定基金的持仓信息同步

    - **fund_code**: 基金代码
    """
    fund = FundService.get_fund_by_code(db, fund_code)
    if not fund:
        raise HTTPException(status_code=404, detail=f"基金 {fund_code} 不存在")

    try:
        count = FundHoldingService.sync_holdings_for_fund(db, fund_code)
        return {
            "message": f"成功同步基金 {fund_code} 的 {count} 条持仓记录",
            "fund_code": fund_code,
            "count": count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"同步失败: {str(e)}")


@router.post("/sync/holdings", summary="手动同步所有基金持仓")
async def sync_all_holdings(db: Session = Depends(get_db)):
    """
    手动触发所有基金的持仓信息同步
    """
    try:
        count = FundHoldingService.sync_all_holdings(db)
        return {"message": f"成功同步 {count} 条持仓记录", "count": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"同步失败: {str(e)}")
