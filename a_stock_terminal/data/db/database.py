"""
数据库连接和初始化
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from config.settings import settings

# 创建数据库引擎
engine = create_engine(
    f"sqlite:///{settings.database.db_path}",
    echo=settings.database.echo,
    connect_args={"check_same_thread": False}
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 声明基类
Base = declarative_base()


def get_db():
    """获取数据库会话依赖"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库表"""
    from .models import (
        StockBasic, StockDaily, StockQuoteRealtime,
        FinIndicator, FinIncome, FinBalance, FinCashflow,
        ShareholderCount, TopShareholder,
        BoardIndustry, BoardConcept, BoardMember,
        FactorValue, StockScore, AIAnalysisLog
    )
    Base.metadata.create_all(bind=engine)
    return True
