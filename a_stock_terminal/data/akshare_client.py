"""
AKShare 数据客户端 - 封装所有 AKShare 接口调用
提供统一的数据获取接口，支持缓存和错误处理
"""
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class AKShareClient:
    """AKShare 数据客户端"""
    
    def __init__(self):
        self._cache: Dict[str, Any] = {}
        self._cache_expiry: Dict[str, datetime] = {}
    
    def get_stock_spot(self) -> Optional[pd.DataFrame]:
        """获取沪深京 A 股实时行情"""
        try:
            df = ak.stock_zh_a_spot_em()
            return df
        except Exception as e:
            logger.error(f"获取实时行情失败：{e}")
            return None
    
    def get_stock_history(
        self, 
        symbol: str, 
        period: str = "daily",
        start_date: str = "20200101",
        end_date: str = None,
        adjust: str = "qfq"
    ) -> Optional[pd.DataFrame]:
        """
        获取个股历史行情
        
        Args:
            symbol: 股票代码 (如 000001)
            period: 周期 (daily/weekly/monthly)
            start_date: 开始日期 (YYYYMMDD)
            end_date: 结束日期 (YYYYMMDD)
            adjust: 复权类型 (qfq/hfq/qfq)
        """
        if end_date is None:
            end_date = datetime.now().strftime("%Y%m%d")
        
        try:
            df = ak.stock_zh_a_hist(
                symbol=symbol,
                period=period,
                start_date=start_date,
                end_date=end_date,
                adjust=adjust
            )
            return df
        except Exception as e:
            logger.error(f"获取历史行情失败 {symbol}: {e}")
            return None
    
    def get_industry_list(self) -> Optional[pd.DataFrame]:
        """获取行业板块列表"""
        try:
            df = ak.stock_board_industry_name_em()
            return df
        except Exception as e:
            logger.error(f"获取行业列表失败：{e}")
            return None
    
    def get_industry_cons(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取行业成分股"""
        try:
            df = ak.stock_board_industry_cons_em(symbol=symbol)
            return df
        except Exception as e:
            logger.error(f"获取行业成分股失败 {symbol}: {e}")
            return None
    
    def get_concept_list(self) -> Optional[pd.DataFrame]:
        """获取概念板块列表"""
        try:
            df = ak.stock_board_concept_name_em()
            return df
        except Exception as e:
            logger.error(f"获取概念列表失败：{e}")
            return None
    
    def get_concept_cons(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取概念成分股"""
        try:
            df = ak.stock_board_concept_cons_em(symbol=symbol)
            return df
        except Exception as e:
            logger.error(f"获取概念成分股失败 {symbol}: {e}")
            return None
    
    def get_financial_indicator(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取财务指标"""
        # 注意：AKShare 财务接口可能变化，需要适配
        try:
            # 使用东方财富接口
            df = ak.stock_financial_analysis_indicator(symbol=symbol)
            return df
        except Exception as e:
            logger.error(f"获取财务指标失败 {symbol}: {e}")
            return None
    
    def get_income_statement(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取利润表"""
        try:
            df = ak.stock_profit_sheet_by_report_em(symbol=symbol)
            return df
        except Exception as e:
            logger.error(f"获取利润表失败 {symbol}: {e}")
            return None
    
    def get_balance_sheet(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取资产负债表"""
        try:
            df = ak.stock_balance_sheet_by_report_em(symbol=symbol)
            return df
        except Exception as e:
            logger.error(f"获取资产负债表失败 {symbol}: {e}")
            return None
    
    def get_cash_flow_statement(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取现金流量表"""
        try:
            df = ak.stock_cash_flow_sheet_by_report_em(symbol=symbol)
            return df
        except Exception as e:
            logger.error(f"获取现金流量表失败 {symbol}: {e}")
            return None
    
    def get_shareholder_count(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取股东人数"""
        try:
            # 尝试多个接口
            try:
                df = ak.stock_hold_num_cninfo(symbol=symbol)
            except:
                df = ak.stock_shareholder_change(symbol=symbol)
            return df
        except Exception as e:
            logger.error(f"获取股东人数失败 {symbol}: {e}")
            return None
    
    def get_top_shareholders(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取十大股东"""
        try:
            df = ak.stock_info_top_ten_holder(symbol=symbol)
            return df
        except Exception as e:
            logger.error(f"获取十大股东失败 {symbol}: {e}")
            return None
    
    def get_stock_info(self, symbol: str) -> Optional[Dict]:
        """获取股票基本信息"""
        try:
            # 从实时行情中提取
            spot_df = self.get_stock_spot()
            if spot_df is not None:
                row = spot_df[spot_df['代码'] == symbol]
                if not row.empty:
                    return row.iloc[0].to_dict()
        except Exception as e:
            logger.error(f"获取股票信息失败 {symbol}: {e}")
        return None


# 全局单例
ak_client = AKShareClient()
