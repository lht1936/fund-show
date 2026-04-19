from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from database import engine, Base
from routers import router
from scheduler import fund_scheduler
from config import get_settings

settings = get_settings()

# 配置日志
logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("应用启动中...")

    # 创建数据库表
    Base.metadata.create_all(bind=engine)
    logger.info("数据库表创建完成")

    # 启动定时任务调度器
    fund_scheduler.start()

    yield

    # 关闭时执行
    logger.info("应用关闭中...")
    fund_scheduler.shutdown()


# 创建FastAPI应用
app = FastAPI(
    title="基金数据服务API",
    description="基于akshare的海外投资基金数据服务，提供基金净值和持仓信息查询",
    version="1.0.0",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(router, prefix="/api/v1", tags=["基金数据"])


@app.get("/", summary="根路径")
async def root():
    """API根路径"""
    return {
        "message": "基金数据服务API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health", summary="健康检查")
async def health_check():
    """服务健康检查"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=settings.DEBUG
    )
