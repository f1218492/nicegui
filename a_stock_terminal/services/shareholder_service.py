"""
股东数据服务层
"""
import pandas as pd
from typing import Dict, List, Optional
from data.akshare_client import AKShareClient
from data.models import init_db, Shareholder
from utils.logger import get_logger

logger = get_logger(__name__)


class ShareholderService:
    """股东数据服务"""
    
    def __init__(self):
        self.client = AKShareClient()
        self.db_session = init_db()
    
    def get_shareholder_count(self, symbol: str) -> pd.DataFrame:
        """获取股东人数"""
        return self.client.get_shareholder_count(symbol)
    
    def get_top_holders(self, symbol: str) -> pd.DataFrame:
        """获取十大股东"""
        return self.client.get_top_holders(symbol)
    
    def analyze_holder_trend(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        分析股东人数趋势
        
        Args:
            df: 股东人数 DataFrame，需包含'报告期'和'股东户数'列
        
        Returns:
            添加了环比变化和人均持股的 DataFrame
        """
        if df.empty:
            return df
        
        result = df.copy()
        
        # 计算环比变化
        if '股东户数' in result.columns:
            result['change_pct'] = result['股东户数'].pct_change() * 100
            result['change_pct'] = result['change_pct'].fillna(0)
        
        # 计算人均持股（如果有总股本数据）
        # 这里简化处理，实际需要根据总股本计算
        
        return result
