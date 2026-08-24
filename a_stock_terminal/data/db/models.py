"""
数据库模型定义 - SQLAlchemy ORM
覆盖：股票基本信息、行情、财务、股东、板块、因子、AI 分析记录等
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Column, Integer, String, Float, Date, DateTime, Boolean, Text, 
    create_engine, Index
)
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()


class StockBasic(Base):
    """股票基本信息表"""
    __tablename__ = 'stock_basic'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), unique=True, nullable=False, index=True)  # 股票代码
    name = Column(String(50), nullable=False)  # 股票名称
    market = Column(String(10))  # 市场：沪深京/创业板/科创板等
    industry = Column(String(100))  # 所属行业
    listing_date = Column(Date)  # 上市日期
    status = Column(String(20), default='active')  # 状态
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    __table_args__ = (Index('idx_code', 'code'),)


class StockQuote(Base):
    """实时行情快照表"""
    __tablename__ = 'stock_quote'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    trade_date = Column(Date, nullable=False)
    trade_time = Column(DateTime, nullable=False)
    price = Column(Float)  # 最新价
    change_pct = Column(Float)  # 涨跌幅%
    change_amt = Column(Float)  # 涨跌额
    volume = Column(Float)  # 成交量
    amount = Column(Float)  # 成交额
    turnover_rate = Column(Float)  # 换手率%
    pe_ratio = Column(Float)  # 市盈率
    pb_ratio = Column(Float)  # 市净率
    total_mv = Column(Float)  # 总市值
    float_mv = Column(Float)  # 流通市值
    high_60d = Column(Float)  # 60 日涨跌幅
    ytd_chg = Column(Float)  # 年初至今涨跌幅
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (Index('idx_code_date', 'code', 'trade_date'),)


class StockDaily(Base):
    """日线行情表"""
    __tablename__ = 'stock_daily'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    trade_date = Column(Date, nullable=False)
    open_price = Column(Float)  # 开盘
    close_price = Column(Float)  # 收盘
    high_price = Column(Float)  # 最高
    low_price = Column(Float)  # 最低
    volume = Column(Float)  # 成交量
    amount = Column(Float)  # 成交额
    amplitude = Column(Float)  # 振幅
    change_pct = Column(Float)  # 涨跌幅
    change_amt = Column(Float)  # 涨跌额
    pre_close = Column(Float)  # 昨收
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (Index('idx_daily_code_date', 'code', 'trade_date'),)


class FinancialIndicator(Base):
    """财务指标表"""
    __tablename__ = 'financial_indicator'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    report_date = Column(Date, nullable=False)  # 报告期
    revenue = Column(Float)  # 营业收入
    revenue_growth = Column(Float)  # 营收增长率
    net_profit = Column(Float)  # 净利润
    net_profit_growth = Column(Float)  # 净利润增长率
    deduct_net_profit = Column(Float)  # 扣非净利润
    roe = Column(Float)  # ROE
    roa = Column(Float)  # ROA
    gross_margin = Column(Float)  # 毛利率
    net_margin = Column(Float)  # 净利率
    debt_ratio = Column(Float)  # 资产负债率
    current_ratio = Column(Float)  # 流动比率
    quick_ratio = Column(Float)  # 速动比率
    eps = Column(Float)  # 每股收益
    bps = Column(Float)  # 每股净资产
    operating_cashflow = Column(Float)  # 经营现金流
    free_cashflow = Column(Float)  # 自由现金流
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (Index('idx_fin_code_date', 'code', 'report_date'),)


class IncomeStatement(Base):
    """利润表"""
    __tablename__ = 'income_statement'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    report_date = Column(Date, nullable=False)
    total_revenue = Column(Float)
    operating_revenue = Column(Float)
    operating_cost = Column(Float)
    tax_surcharges = Column(Float)
    selling_expense = Column(Float)
    admin_expense = Column(Float)
    rd_expense = Column(Float)
    financial_expense = Column(Float)
    operating_profit = Column(Float)
    non_operating_income = Column(Float)
    non_operating_expense = Column(Float)
    total_profit = Column(Float)
    income_tax = Column(Float)
    net_profit = Column(Float)
    minority_interest = Column(Float)
    parent_net_profit = Column(Float)
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (Index('idx_income_code_date', 'code', 'report_date'),)


class BalanceSheet(Base):
    """资产负债表"""
    __tablename__ = 'balance_sheet'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    report_date = Column(Date, nullable=False)
    total_assets = Column(Float)
    current_assets = Column(Float)
    cash = Column(Float)
    accounts_receivable = Column(Float)
    inventory = Column(Float)
    non_current_assets = Column(Float)
    fixed_assets = Column(Float)
    intangible_assets = Column(Float)
    goodwill = Column(Float)
    total_liabilities = Column(Float)
    current_liabilities = Column(Float)
    non_current_liabilities = Column(Float)
    long_term_debt = Column(Float)
    total_equity = Column(Float)
    parent_equity = Column(Float)
    minority_interest = Column(Float)
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (Index('idx_balance_code_date', 'code', 'report_date'),)


class CashFlowStatement(Base):
    """现金流量表"""
    __tablename__ = 'cashflow_statement'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    report_date = Column(Date, nullable=False)
    operating_cash_in = Column(Float)
    operating_cash_out = Column(Float)
    operating_cashflow_net = Column(Float)
    investing_cash_in = Column(Float)
    investing_cash_out = Column(Float)
    investing_cashflow_net = Column(Float)
    financing_cash_in = Column(Float)
    financing_cash_out = Column(Float)
    financing_cashflow_net = Column(Float)
    cash_increase = Column(Float)
    ending_cash = Column(Float)
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (Index('idx_cash_code_date', 'code', 'report_date'),)


class ShareholderCount(Base):
    """股东人数表"""
    __tablename__ = 'shareholder_count'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    report_date = Column(Date, nullable=False)
    holder_count = Column(Integer)  # 股东户数
    holder_change = Column(Float)  # 环比变化
    avg_hold = Column(Float)  # 人均持股
    concentration = Column(Float)  # 筹码集中度
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (Index('idx_holder_code_date', 'code', 'report_date'),)


class IndustryBoard(Base):
    """行业板块表"""
    __tablename__ = 'industry_board'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(20), unique=True)
    name = Column(String(100), nullable=False)
    change_pct = Column(Float)
    amount = Column(Float)
    rise_count = Column(Integer)  # 上涨家数
    fall_count = Column(Integer)  # 下跌家数
    limit_up = Column(Integer)  # 涨停数
    limit_down = Column(Integer)  # 跌停数
    pe_avg = Column(Float)  # 行业平均 PE
    pb_avg = Column(Float)  # 行业平均 PB
    score = Column(Float)  # 行业强度评分
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class ConceptBoard(Base):
    """概念板块表"""
    __tablename__ = 'concept_board'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(20), unique=True)
    name = Column(String(100), nullable=False)
    change_pct = Column(Float)
    amount = Column(Float)
    rise_count = Column(Integer)
    fall_count = Column(Integer)
    hot_score = Column(Float)  # 热度评分
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class BoardMember(Base):
    """板块成分股关联表"""
    __tablename__ = 'board_member'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    board_type = Column(String(20), nullable=False)  # industry/concept
    board_code = Column(String(20), nullable=False)
    stock_code = Column(String(10), nullable=False)
    weight = Column(Float)  # 权重
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (Index('idx_board_type_code', 'board_type', 'board_code'),)


class FactorValue(Base):
    """因子值缓存表"""
    __tablename__ = 'factor_value'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    calc_date = Column(Date, nullable=False)
    factor_name = Column(String(50), nullable=False)
    factor_value = Column(Float)
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (Index('idx_factor_code_date', 'code', 'calc_date', 'factor_name'),)


class StockScore(Base):
    """股票综合评分表"""
    __tablename__ = 'stock_score'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    calc_date = Column(Date, nullable=False)
    total_score = Column(Float)  # 综合评分
    basic_score = Column(Float)  # 基本面
    trend_score = Column(Float)  # 技术趋势
    value_score = Column(Float)  # 估值
    industry_score = Column(Float)  # 行业景气
    holder_score = Column(Float)  # 筹码
    rating = Column(String(20))  # AI 评级
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (Index('idx_score_code_date', 'code', 'calc_date'),)


class AIAnalysisLog(Base):
    """AI 分析记录表"""
    __tablename__ = 'ai_analysis_log'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    target_type = Column(String(20), nullable=False)  # stock/industry/concept/finance
    target_code = Column(String(20), nullable=False)
    analysis_type = Column(String(50), nullable=False)  # stock/finance/industry/concept
    prompt = Column(Text)
    response = Column(Text)
    model = Column(String(50))
    tokens_used = Column(Integer)
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (Index('idx_ai_target', 'target_type', 'target_code'),)


# 数据库会话工厂
def create_session_factory(db_url: str = "sqlite:///a_stock.db"):
    engine = create_engine(db_url, echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    return SessionLocal
