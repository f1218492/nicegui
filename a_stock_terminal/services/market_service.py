"""
市场数据服务层
"""
import pandas as pd
from typing import Optional, List, Dict
from data.akshare_client import AKShareClient
from data.models import init_db, StockQuote, StockBasic
from sqlalchemy import and_
from datetime import datetime, date
from utils.logger import get_logger

logger = get_logger(__name__)


class MarketService:
    """市场数据服务"""
    
    def __init__(self):
        self.client = AKShareClient()
        self.db_session = init_db()
    
    def get_all_stocks(self) -> pd.DataFrame:
        """获取全部 A 股实时行情"""
        return self.client.get_stock_spot()
    
    def get_market_overview(self) -> Dict:
        """获取市场概览"""
        return self.client.get_market_overview()
    
    def filter_stocks(
        self,
        df: pd.DataFrame,
        market: str = 'all',
        price_min: float = 0,
        price_max: float = 10000,
        pct_chg_min: float = -10,
        pct_chg_max: float = 10,
        market_cap_min: float = 0,
        market_cap_max: float = 100000,
        pe_min: float = 0,
        pe_max: float = 1000,
        turnover_min: float = 0,
        turnover_max: float = 100
    ) -> pd.DataFrame:
        """
        筛选股票
        
        Args:
            df: 原始数据
            market: 市场 (all/sh/sz/bj)
            price_min/max: 价格范围
            pct_chg_min/max: 涨跌幅范围
            market_cap_min/max: 市值范围 (亿)
            pe_min/max: PE 范围
            turnover_min/max: 换手率范围
        """
        if df.empty:
            return df
        
        result = df.copy()
        
        # 市场筛选
        if market != 'all':
            if '代码' in result.columns:
                if market == 'sh':
                    result = result[result['代码'].str.startswith('6')]
                elif market == 'sz':
                    result = result[~result['代码'].str.startswith(('6', '8', '4'))]
                elif market == 'bj':
                    result = result[result['代码'].str.startswith(('8', '4'))]
        
        # 价格筛选
        if '最新价' in result.columns:
            result = result[(result['最新价'] >= price_min) & (result['最新价'] <= price_max)]
        
        # 涨跌幅筛选
        if '涨幅' in result.columns:
            result = result[(result['涨幅'] >= pct_chg_min) & (result['涨幅'] <= pct_chg_max)]
        
        # 市值筛选 (转换为亿)
        if '总市值' in result.columns:
            result = result[
                (result['总市值'] >= market_cap_min * 1e8) & 
                (result['总市值'] <= market_cap_max * 1e8)
            ]
        
        # PE 筛选
        if '市盈率 - 动态' in result.columns:
            result = result[
                (result['市盈率 - 动态'] >= pe_min) & 
                (result['市盈率 - 动态'] <= pe_max)
            ]
        
        # 换手率筛选
        if '换手率' in result.columns:
            result = result[
                (result['换手率'] >= turnover_min) & 
                (result['换手率'] <= turnover_max)
            ]
        
        return result
    
    def save_quote_to_db(self, df: pd.DataFrame):
        """保存行情到数据库"""
        try:
            if df.empty:
                return
            
            today = date.today()
            
            for _, row in df.iterrows():
                quote = StockQuote(
                    code=row.get('代码', ''),
                    trade_date=today,
                    price=row.get('最新价', 0),
                    change=row.get('涨跌额', 0),
                    pct_chg=row.get('涨幅', 0),
                    volume=row.get('成交量', 0),
                    amount=row.get('成交额', 0),
                    turnover=row.get('换手率', 0),
                    pe=row.get('市盈率 - 动态', 0),
                    pb=row.get('市净率', 0),
                    market_cap=row.get('总市值', 0),
                    float_market_cap=row.get('流通市值', 0)
                )
                self.db_session.add(quote)
            
            self.db_session.commit()
            logger.info(f"保存 {len(df)} 条行情到数据库")
        except Exception as e:
            logger.error(f"保存行情到数据库失败：{e}")
            self.db_session.rollback()
    
    def search_stock(self, keyword: str, df: pd.DataFrame) -> pd.DataFrame:
        """搜索股票（代码或名称）"""
        if df.empty or not keyword:
            return df
        
        keyword = keyword.upper()
        mask = df['代码'].astype(str).str.contains(keyword) | \
               df['名称'].astype(str).str.contains(keyword, case=False)
        return df[mask]
