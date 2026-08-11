"""
配置文件
"""
import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent

# 数据库配置
DATABASE_PATH = PROJECT_ROOT / "data" / "astock.db"

# 数据源配置
DATA_SOURCE = "akshare"  # 支持 akshare, tushare

# 日志配置
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# 防止未来数据泄露的关键配置
# 公告发布时间为T日20:00，则最早交易时间只能是T+1日
ANNOUNCEMENT_TRADE_DELAY_DAYS = 1

# 财报发布日期后允许交易的最小天数（确保财报已公开）
FINANCIAL_REPORT_TRADE_DELAY_DAYS = 1
