"""
配置文件
"""
import os

# 数据库配置
DATABASE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'stock.db')

# AKShare 配置
AKSHARE_TIMEOUT = 30  # 秒

# 刷新间隔
REFRESH_INTERVAL = 60  # 秒（实时行情刷新）

# 日志配置
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

# 市场代码映射
MARKET_MAP = {
    'sh': '沪 A',
    'sz': '深 A',
    'bj': '北交所',
}

# 默认筛选条件
DEFAULT_FILTERS = {
    'price_min': 0,
    'price_max': 10000,
    'pct_chg_min': -10,
    'pct_chg_max': 10,
    'market_cap_min': 0,
    'market_cap_max': 100000,
    'pe_min': 0,
    'pe_max': 1000,
    'turnover_min': 0,
    'turnover_max': 100,
}
