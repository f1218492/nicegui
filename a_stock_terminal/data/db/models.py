"""
数据库模型定义
包含所有 SQLAlchemy ORM 模型
"""
from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, Index, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class StockBasic(Base):
    """股票基本信息表"""
    __tablename__ = 'stock_basic'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), unique=True, nullable=False, index=True)  # 股票代码
    name = Column(String(50), nullable=False)  # 股票名称
    market = Column(String(10))  # 市场：sh/sz/bj
    industry = Column(String(100))  # 所属行业
    listing_date = Column(Date)  # 上市日期
    status = Column(String(20), default='L')  # 状态：L 上市/D 退市/P 暂停
    
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    __table_args__ = (
        Index('idx_code_market', 'code', 'market'),
    )


class StockDaily(Base):
    """股票日线行情表"""
    __tablename__ = 'stock_daily'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    trade_date = Column(Date, nullable=False, index=True)
    
    open_price = Column(Float)  # 开盘价
    close_price = Column(Float)  # 收盘价
    high_price = Column(Float)  # 最高价
    low_price = Column(Float)  # 最低价
    volume = Column(Float)  # 成交量 (股)
    amount = Column(Float)  # 成交额 (元)
    
    ma5 = Column(Float)
    ma10 = Column(Float)
    ma20 = Column(Float)
    ma60 = Column(Float)
    
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (
        Index('idx_code_date', 'code', 'trade_date', unique=True),
    )


class StockQuoteRealtime(Base):
    """股票实时行情快照表"""
    __tablename__ = 'stock_quote_realtime'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), unique=True, nullable=False, index=True)
    update_time = Column(DateTime, default=datetime.now, index=True)
    
    price = Column(Float)  # 最新价
    pct_chg = Column(Float)  # 涨跌幅%
    change = Column(Float)  # 涨跌额
    volume = Column(Float)  # 成交量
    amount = Column(Float)  # 成交额
    turnover = Column(Float)  # 换手率%
    pe_ratio = Column(Float)  # 市盈率
    pb_ratio = Column(Float)  # 市净率
    total_mv = Column(Float)  # 总市值
    float_mv = Column(Float)  # 流通市值
    chg_60d = Column(Float)  # 60 日涨跌幅
    chg_ytd = Column(Float)  # 年初至今涨跌幅


class FinIndicator(Base):
    """财务指标表"""
    __tablename__ = 'fin_indicator'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    report_date = Column(Date, nullable=False, index=True)  # 报告期
    
    revenue = Column(Float)  # 营业收入
    revenue_growth = Column(Float)  # 营收增长率%
    net_profit = Column(Float)  # 净利润
    net_profit_growth = Column(Float)  # 净利润增长率%
    deduct_net_profit = Column(Float)  # 扣非净利润
    
    roe = Column(Float)  # ROE%
    roa = Column(Float)  # ROA%
    gross_margin = Column(Float)  # 毛利率%
    net_margin = Column(Float)  # 净利率%
    
    debt_ratio = Column(Float)  # 资产负债率%
    current_ratio = Column(Float)  # 流动比率
    quick_ratio = Column(Float)  # 速动比率
    
    eps = Column(Float)  # 每股收益
    bps = Column(Float)  # 每股净资产
    
    operating_cashflow = Column(Float)  # 经营现金流
    free_cashflow = Column(Float)  # 自由现金流
    
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (
        Index('idx_code_report', 'code', 'report_date', unique=True),
    )


class FinIncome(Base):
    """利润表"""
    __tablename__ = 'fin_income'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    report_date = Column(Date, nullable=False, index=True)
    
    total_revenue = Column(Float)
    operating_revenue = Column(Float)
    operating_cost = Column(Float)
    operating_profit = Column(Float)
    total_profit = Column(Float)
    net_profit = Column(Float)
    deduct_net_profit = Column(Float)
    
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (
        Index('idx_income_code_date', 'code', 'report_date', unique=True),
    )


class FinBalance(Base):
    """资产负债表"""
    __tablename__ = 'fin_balance'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    report_date = Column(Date, nullable=False, index=True)
    
    total_assets = Column(Float)
    total_liabilities = Column(Float)
    total_equity = Column(Float)
    retained_earnings = Column(Float)
    
    current_assets = Column(Float)
    current_liabilities = Column(Float)
    
    accounts_receivable = Column(Float)
    inventory = Column(Float)
    goodwill = Column(Float)
    
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (
        Index('idx_balance_code_date', 'code', 'report_date', unique=True),
    )


class FinCashflow(Base):
    """现金流量表"""
    __tablename__ = 'fin_cashflow'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    report_date = Column(Date, nullable=False, index=True)
    
    operating_cashflow = Column(Float)
    investing_cashflow = Column(Float)
    financing_cashflow = Column(Float)
    free_cashflow = Column(Float)
    
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (
        Index('idx_cashflow_code_date', 'code', 'report_date', unique=True),
    )


class ShareholderCount(Base):
    """股东人数表"""
    __tablename__ = 'shareholder_count'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    report_date = Column(Date, nullable=False, index=True)
    
    holder_count = Column(Integer)  # 股东户数
    avg_hold = Column(Float)  # 人均持股数
    change_ratio = Column(Float)  # 环比变化%
    
    created_at = Column(DateTime, default=datetime.now)
    
    __table_args__ = (
        Index('idx_holder_code_date', 'code', 'report_date', unique=True),
    )


class TopShareholder(Base):
    """十大股东表"""
    __tablename__ = 'top_shareholders'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    report_date = Column(Date, nullable=False, index=True)
    
    shareholder_name = Column(String(100))
    share_count = Column(Float)
    ratio = Column(Float)  # 持股比例%
    change = Column(Float)  # 持股变化
    
    created_at = Column(DateTime, default=datetime.now)


class BoardIndustry(Base):
    """行业板块表"""
    __tablename__ = 'board_industry'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(20), unique=True, nullable=False)
    name = Column(String(100), nullable=False, index=True)
    
    pct_chg = Column(Float)  # 涨跌幅%
    amount = Column(Float)  # 成交额
    rise_count = Column(Integer)  # 上涨家数
    fall_count = Column(Integer)  # 下跌家数
    limit_up = Column(Integer)  # 涨停数
    limit_down = Column(Integer)  # 跌停数
    
    industry_pe = Column(Float)  # 行业 PE
    industry_pb = Column(Float)  # 行业 PB
    
    score = Column(Float)  # 行业强度评分
    
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class BoardConcept(Base):
    """概念板块表"""
    __tablename__ = 'board_concept'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(20), unique=True, nullable=False)
    name = Column(String(100), nullable=False, index=True)
    
    pct_chg = Column(Float)
    amount = Column(Float)
    rise_count = Column(Integer)
    fall_count = Column(Integer)
    
    hot_score = Column(Float)  # 概念热度
    
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class BoardMember(Base):
    """板块成分关联表"""
    __tablename__ = 'board_member'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    board_code = Column(String(20), nullable=False, index=True)
    board_type = Column(String(20))  # industry/concept
    stock_code = Column(String(10), nullable=False, index=True)
    
    is_leader = Column(Boolean, default=False)  # 是否龙头股
    
    __table_args__ = (
        Index('idx_board_stock', 'board_code', 'board_type', 'stock_code', unique=True),
    )


class FactorValue(Base):
    """因子值缓存表"""
    __tablename__ = 'factor_values'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    calc_date = Column(Date, nullable=False, index=True)
    
    factor_name = Column(String(50), nullable=False)
    factor_value = Column(Float)
    
    __table_args__ = (
        Index('idx_factor_code_name', 'code', 'factor_name', 'calc_date', unique=True),
    )


class StockScore(Base):
    """股票综合评分表"""
    __tablename__ = 'stock_scores'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), unique=True, nullable=False, index=True)
    calc_date = Column(DateTime, default=datetime.now, index=True)
    
    fundamental_score = Column(Float)  # 基本面评分
    trend_score = Column(Float)  # 趋势评分
    valuation_score = Column(Float)  # 估值评分
    industry_score = Column(Float)  # 行业景气评分
    chip_score = Column(Float)  # 筹码评分
    
    total_score = Column(Float)  # 综合评分
    rating = Column(String(10))  # AI 评级
    
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class AIAnalysisLog(Base):
    """AI 分析记录表"""
    __tablename__ = 'ai_analysis_log'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    analysis_type = Column(String(50), nullable=False, index=True)  # stock/finance/industry/concept
    target_id = Column(String(50), nullable=False, index=True)  # 股票代码/行业代码等
    
    prompt = Column(Text)  # 输入提示词
    response = Column(Text)  # AI 响应内容
    
    model_used = Column(String(50))  # 使用的模型
    tokens_used = Column(Integer)  # 消耗 token 数
    
    created_at = Column(DateTime, default=datetime.now, index=True)
    
    __table_args__ = (
        Index('idx_analysis_target', 'analysis_type', 'target_id', 'created_at'),
    )
