"""
数据库模型定义
"""
from sqlalchemy import create_engine, Column, String, Float, Integer, Date, DateTime, ForeignKey, Text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime
from config.settings import DATABASE_PATH

Base = declarative_base()


class StockBasic(Base):
    """股票基本信息表"""
    __tablename__ = 'stock_basic'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), unique=True, nullable=False, index=True)  # 股票代码
    name = Column(String(50), nullable=False)  # 股票名称
    market = Column(String(10))  # 市场 (sh/sz/bj)
    industry = Column(String(100))  # 所属行业
    listing_date = Column(Date)  # 上市日期
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class StockQuote(Base):
    """股票实时行情表"""
    __tablename__ = 'stock_quote'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    trade_date = Column(Date, nullable=False, index=True)
    price = Column(Float)  # 最新价
    change = Column(Float)  # 涨跌额
    pct_chg = Column(Float)  # 涨跌幅
    volume = Column(Float)  # 成交量 (手)
    amount = Column(Float)  # 成交额 (元)
    turnover = Column(Float)  # 换手率
    pe = Column(Float)  # 市盈率
    pb = Column(Float)  # 市净率
    market_cap = Column(Float)  # 总市值
    float_market_cap = Column(Float)  # 流通市值
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (
        {'sqlite_autoincrement': True}
    )


class StockDaily(Base):
    """股票日线数据表"""
    __tablename__ = 'stock_daily'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    open_price = Column(Float)  # 开盘价
    close_price = Column(Float)  # 收盘价
    high_price = Column(Float)  # 最高价
    low_price = Column(Float)  # 最低价
    volume = Column(Float)  # 成交量
    amount = Column(Float)  # 成交额
    adjust_flag = Column(String(10))  # 复权标志 (qfq/hfq/none)
    created_at = Column(DateTime, default=datetime.now)


class FinancialIndicator(Base):
    """财务指标表"""
    __tablename__ = 'financial_indicator'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    report_date = Column(Date, nullable=False, index=True)
    roe = Column(Float)  # ROE
    eps = Column(Float)  # 每股收益
    gross_margin = Column(Float)  # 毛利率
    net_margin = Column(Float)  # 净利率
    debt_ratio = Column(Float)  # 资产负债率
    created_at = Column(DateTime, default=datetime.now)


class Shareholder(Base):
    """股东人数表"""
    __tablename__ = 'shareholder'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    report_date = Column(Date, nullable=False, index=True)
    holder_count = Column(Integer)  # 股东人数
    avg_hold = Column(Float)  # 人均持股数
    change_pct = Column(Float)  # 环比变化
    created_at = Column(DateTime, default=datetime.now)


class IndustryBoard(Base):
    """行业板块表"""
    __tablename__ = 'industry_board'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    pct_chg = Column(Float)  # 涨跌幅
    amount = Column(Float)  # 成交额
    rise_count = Column(Integer)  # 上涨家数
    fall_count = Column(Integer)  # 下跌家数
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class ConceptBoard(Base):
    """概念板块表"""
    __tablename__ = 'concept_board'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    pct_chg = Column(Float)  # 涨跌幅
    amount = Column(Float)  # 成交额
    rise_count = Column(Integer)  # 上涨家数
    fall_count = Column(Integer)  # 下跌家数
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


def init_db():
    """初始化数据库"""
    engine = create_engine(f'sqlite:///{DATABASE_PATH}')
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return Session()
