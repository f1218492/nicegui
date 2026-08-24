"""
财务数据服务层
"""
import pandas as pd
from typing import Dict, List, Optional
from data.akshare_client import AKShareClient
from data.models import init_db, FinancialIndicator
from utils.logger import get_logger

logger = get_logger(__name__)


class FinanceService:
    """财务数据服务"""
    
    def __init__(self):
        self.client = AKShareClient()
        self.db_session = init_db()
    
    def get_financial_indicator(self, symbol: str) -> pd.DataFrame:
        """获取财务指标"""
        return self.client.get_financial_indicator(symbol)
    
    def get_profit_sheet(self, symbol: str) -> pd.DataFrame:
        """获取利润表"""
        return self.client.get_profit_sheet(symbol)
    
    def get_balance_sheet(self, symbol: str) -> pd.DataFrame:
        """获取资产负债表"""
        return self.client.get_balance_sheet(symbol)
    
    def get_cash_flow_sheet(self, symbol: str) -> pd.DataFrame:
        """获取现金流量表"""
        return self.client.get_cash_flow_sheet(symbol)
    
    def get_all_finance_data(self, symbol: str) -> Dict[str, pd.DataFrame]:
        """获取全部财务数据"""
        return {
            'indicator': self.get_financial_indicator(symbol),
            'profit': self.get_profit_sheet(symbol),
            'balance': self.get_balance_sheet(symbol),
            'cashflow': self.get_cash_flow_sheet(symbol)
        }
