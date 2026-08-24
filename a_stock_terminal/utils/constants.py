"""
常量定义
"""

# 市场代码
MARKET_SH = 'sh'
MARKET_SZ = 'sz'
MARKET_BJ = 'bj'

# 周期类型
PERIOD_DAILY = 'daily'
PERIOD_WEEKLY = 'weekly'
PERIOD_MONTHLY = 'monthly'

# 复权类型
ADJUST_QFQ = 'qfq'      # 前复权
ADJUST_HFQ = 'hfq'      # 后复权
ADJUST_NONE = ''        # 不复权

# 表格列定义 - 实时行情
STOCK_QUOTE_COLUMNS = [
    ('code', '代码'),
    ('name', '名称'),
    ('price', '最新价'),
    ('change', '涨跌额'),
    ('pct_chg', '涨幅%'),
    ('volume', '成交量'),
    ('amount', '成交额'),
    ('turnover', '换手率%'),
    ('pe', 'PE'),
    ('pb', 'PB'),
    ('market_cap', '总市值'),
    ('float_market_cap', '流通市值'),
]

# 表格列定义 - 行业板块
INDUSTRY_COLUMNS = [
    ('name', '行业'),
    ('pct_chg', '涨幅%'),
    ('amount', '成交额'),
    ('rise_count', '上涨'),
    ('fall_count', '下跌'),
]

# 表格列定义 - 概念板块
CONCEPT_COLUMNS = [
    ('name', '概念'),
    ('pct_chg', '涨幅%'),
    ('amount', '成交额'),
    ('rise_count', '上涨'),
    ('fall_count', '下跌'),
]

# 表格列定义 - 财务指标
FINANCE_INDICATOR_COLUMNS = [
    ('report_date', '报告期'),
    ('roe', 'ROE%'),
    ('gross_margin', '毛利率%'),
    ('net_margin', '净利率%'),
    ('debt_ratio', '负债率%'),
    ('eps', 'EPS'),
]

# 表格列定义 - 股东人数
SHAREHOLDER_COLUMNS = [
    ('report_date', '报告期'),
    ('holder_count', '股东人数'),
    ('change_pct', '环比%'),
    ('avg_hold', '人均持股'),
]
