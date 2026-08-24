"""
AKShare 数据源客户端封装
提供统一的数据获取接口，隔离 AKShare 具体实现
"""
import akshare as ak
import pandas as pd
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class AKShareClient:
    """AKShare 数据客户端"""
    
    def __init__(self, timeout: int = 30):
        self.timeout = timeout
    
    # ==================== 行情数据 ====================
    
    def get_stock_spot(self) -> Optional[pd.DataFrame]:
        """获取沪深京 A 股实时行情"""
        try:
            df = ak.stock_zh_a_spot_em()
            logger.info(f"获取实时行情成功，共 {len(df)} 只股票")
            return df
        except Exception as e:
            logger.error(f"获取实时行情失败：{e}")
            return None
    
    def get_stock_history(
        self, 
        symbol: str, 
        period: str = "daily",
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        adjust: str = "qfq"
    ) -> Optional[pd.DataFrame]:
        """
        获取个股历史行情
        
        Args:
            symbol: 股票代码 (如 000001)
            period: 周期 daily/weekly/monthly
            start_date: 开始日期 YYYYMMDD
            end_date: 结束日期 YYYYMMDD
            adjust: 复权类型 qfq/hfq/qfq
        """
        try:
            if start_date is None:
                start_date = (datetime.now() - timedelta(days=365)).strftime("%Y%m%d")
            if end_date is None:
                end_date = datetime.now().strftime("%Y%m%d")
            
            df = ak.stock_zh_a_hist(
                symbol=symbol,
                period=period,
                start_date=start_date,
                end_date=end_date,
                adjust=adjust
            )
            logger.info(f"获取 {symbol} 历史行情成功，共 {len(df)} 条记录")
            return df
        except Exception as e:
            logger.error(f"获取 {symbol} 历史行情失败：{e}")
            return None
    
    # ==================== 行业板块 ====================
    
    def get_industry_list(self) -> Optional[pd.DataFrame]:
        """获取行业板块列表"""
        try:
            df = ak.stock_board_industry_name_em()
            logger.info(f"获取行业板块成功，共 {len(df)} 个行业")
            return df
        except Exception as e:
            logger.error(f"获取行业板块失败：{e}")
            return None
    
    def get_industry_cons(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取行业成分股"""
        try:
            df = ak.stock_board_industry_cons_em(symbol=symbol)
            logger.info(f"获取行业 {symbol} 成分股成功，共 {len(df)} 只股票")
            return df
        except Exception as e:
            logger.error(f"获取行业 {symbol} 成分股失败：{e}")
            return None
    
    def get_industry_history(
        self, 
        symbol: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Optional[pd.DataFrame]:
        """获取行业历史行情"""
        try:
            if start_date is None:
                start_date = (datetime.now() - timedelta(days=365)).strftime("%Y%m%d")
            if end_date is None:
                end_date = datetime.now().strftime("%Y%m%d")
            
            df = ak.stock_board_industry_hist_em(
                symbol=symbol,
                start_date=start_date,
                end_date=end_date
            )
            return df
        except Exception as e:
            logger.error(f"获取行业 {symbol} 历史行情失败：{e}")
            return None
    
    # ==================== 概念板块 ====================
    
    def get_concept_list(self) -> Optional[pd.DataFrame]:
        """获取概念板块列表"""
        try:
            df = ak.stock_board_concept_name_em()
            logger.info(f"获取概念板块成功，共 {len(df)} 个概念")
            return df
        except Exception as e:
            logger.error(f"获取概念板块失败：{e}")
            return None
    
    def get_concept_cons(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取概念成分股"""
        try:
            df = ak.stock_board_concept_cons_em(symbol=symbol)
            logger.info(f"获取概念 {symbol} 成分股成功，共 {len(df)} 只股票")
            return df
        except Exception as e:
            logger.error(f"获取概念 {symbol} 成分股失败：{e}")
            return None
    
    # ==================== 财务数据 ====================
    
    def get_financial_indicator(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取财务指标"""
        try:
            # 确保代码格式正确
            if symbol.startswith('SZ') or symbol.startswith('SH'):
                code = symbol
            elif symbol.startswith('0') or symbol.startswith('3'):
                code = f"SZ{symbol}"
            elif symbol.startswith('6'):
                code = f"SH{symbol}"
            else:
                code = symbol
            
            df = ak.stock_financial_analysis_indicator(symbol=code)
            logger.info(f"获取 {symbol} 财务指标成功")
            return df
        except Exception as e:
            logger.error(f"获取 {symbol} 财务指标失败：{e}")
            return None
    
    def get_profit_sheet(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取利润表"""
        try:
            if symbol.startswith('SZ') or symbol.startswith('SH'):
                code = symbol
            elif symbol.startswith('0') or symbol.startswith('3'):
                code = f"SZ{symbol}"
            elif symbol.startswith('6'):
                code = f"SH{symbol}"
            else:
                code = symbol
            
            df = ak.stock_profit_sheet_by_report_em(symbol=code)
            return df
        except Exception as e:
            logger.error(f"获取 {symbol} 利润表失败：{e}")
            return None
    
    def get_balance_sheet(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取资产负债表"""
        try:
            if symbol.startswith('SZ') or symbol.startswith('SH'):
                code = symbol
            elif symbol.startswith('0') or symbol.startswith('3'):
                code = f"SZ{symbol}"
            elif symbol.startswith('6'):
                code = f"SH{symbol}"
            else:
                code = symbol
            
            df = ak.stock_balance_sheet_by_report_em(symbol=code)
            return df
        except Exception as e:
            logger.error(f"获取 {symbol} 资产负债表失败：{e}")
            return None
    
    def get_cash_flow(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取现金流量表"""
        try:
            if symbol.startswith('SZ') or symbol.startswith('SH'):
                code = symbol
            elif symbol.startswith('0') or symbol.startswith('3'):
                code = f"SZ{symbol}"
            elif symbol.startswith('6'):
                code = f"SH{symbol}"
            else:
                code = symbol
            
            df = ak.stock_cash_flow_sheet_by_report_em(symbol=code)
            return df
        except Exception as e:
            logger.error(f"获取 {symbol} 现金流量表失败：{e}")
            return None
    
    # ==================== 股东数据 ====================
    
    def get_shareholder_count(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取股东人数"""
        try:
            if symbol.startswith('SZ') or symbol.startswith('SH'):
                code = symbol[2:]
            else:
                code = symbol
            
            df = ak.stock_hold_num_cninfo(symbol=code)
            logger.info(f"获取 {symbol} 股东人数成功")
            return df
        except Exception as e:
            logger.error(f"获取 {symbol} 股东人数失败：{e}")
            return None
    
    def get_top_shareholders(self, symbol: str) -> Optional[pd.DataFrame]:
        """获取十大股东"""
        try:
            if symbol.startswith('SZ') or symbol.startswith('SH'):
                code = symbol[2:]
            else:
                code = symbol
            
            df = ak.stock_hold_rank_cninfo(symbol=code)
            return df
        except Exception as e:
            logger.error(f"获取 {symbol} 十大股东失败：{e}")
            return None
    
    # ==================== 市场概览 ====================
    
    def get_market_overview(self) -> Dict[str, Any]:
        """获取市场概览数据"""
        try:
            # 获取上证指数
            sh_df = ak.stock_zh_a_spot_em()
            sh_stocks = sh_df[sh_df['代码'].str.startswith('6')]
            
            # 获取深证成指
            sz_stocks = sh_df[sh_df['代码'].str.startswith(('0', '3'))]
            
            # 获取创业板
            cyb_stocks = sh_df[sh_df['代码'].str.startswith('3')]
            
            overview = {
                'sh': {
                    'count': len(sh_stocks),
                    'avg_pct_chg': sh_stocks['涨跌幅'].mean() if len(sh_stocks) > 0 else 0,
                },
                'sz': {
                    'count': len(sz_stocks),
                    'avg_pct_chg': sz_stocks['涨跌幅'].mean() if len(sz_stocks) > 0 else 0,
                },
                'cyb': {
                    'count': len(cyb_stocks),
                    'avg_pct_chg': cyb_stocks['涨跌幅'].mean() if len(cyb_stocks) > 0 else 0,
                }
            }
            
            return overview
        except Exception as e:
            logger.error(f"获取市场概览失败：{e}")
            return {}


# 全局单例
ak_client = AKShareClient()
