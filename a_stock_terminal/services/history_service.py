"""
历史行情服务层
"""
import pandas as pd
from typing import Optional
from data.akshare_client import AKShareClient
from data.models import init_db, StockDaily
from datetime import datetime, date
from utils.logger import get_logger
from utils.constants import PERIOD_DAILY, PERIOD_WEEKLY, PERIOD_MONTHLY, ADJUST_QFQ, ADJUST_HFQ, ADJUST_NONE

logger = get_logger(__name__)


class HistoryService:
    """历史行情服务"""
    
    def __init__(self):
        self.client = AKShareClient()
        self.db_session = init_db()
    
    def get_history(
        self,
        symbol: str,
        period: str = PERIOD_DAILY,
        start_date: str = None,
        end_date: str = None,
        adjust: str = ADJUST_QFQ
    ) -> pd.DataFrame:
        """获取个股历史行情"""
        return self.client.get_stock_history(
            symbol=symbol,
            period=period,
            start_date=start_date,
            end_date=end_date,
            adjust=adjust
        )
    
    def save_history_to_db(self, df: pd.DataFrame, symbol: str, adjust: str = ADJUST_QFQ):
        """保存历史行情到数据库"""
        try:
            if df.empty:
                return
            
            for _, row in df.iterrows():
                daily = StockDaily(
                    code=symbol,
                    date=pd.to_datetime(row.get('日期', '')).date(),
                    open_price=row.get('开盘', 0),
                    close_price=row.get('收盘', 0),
                    high_price=row.get('最高', 0),
                    low_price=row.get('最低', 0),
                    volume=row.get('成交量', 0),
                    amount=row.get('成交额', 0),
                    adjust_flag=adjust
                )
                self.db_session.add(daily)
            
            self.db_session.commit()
            logger.info(f"保存 {len(df)} 条历史数据到数据库")
        except Exception as e:
            logger.error(f"保存历史数据到数据库失败：{e}")
            self.db_session.rollback()
