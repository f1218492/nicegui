"""
AKShare 数据客户端
封装所有 AKShare 调用，提供统一接口
"""
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
from utils.logger import get_logger
from utils.constants import PERIOD_DAILY, PERIOD_WEEKLY, PERIOD_MONTHLY, ADJUST_QFQ, ADJUST_HFQ, ADJUST_NONE

logger = get_logger(__name__)


class AKShareClient:
    """AKShare 数据客户端"""
    
    def __init__(self):
        pass
    
    # ==================== 实时行情 ====================
    
    def get_stock_spot(self) -> pd.DataFrame:
        """获取沪深京 A 股实时行情"""
        try:
            logger.info("获取 A 股实时行情...")
            df = ak.stock_zh_a_spot_em()
            logger.info(f"获取到 {len(df)} 只股票行情")
            return df
        except Exception as e:
            logger.error(f"获取实时行情失败：{e}")
            return pd.DataFrame()
    
    # ==================== 历史行情 ====================
    
    def get_stock_history(
        self,
        symbol: str,
        period: str = PERIOD_DAILY,
        start_date: str = None,
        end_date: str = None,
        adjust: str = ADJUST_QFQ
    ) -> pd.DataFrame:
        """
        获取个股历史行情
        
        Args:
            symbol: 股票代码 (如 000001)
            period: 周期 (daily/weekly/monthly)
            start_date: 开始日期 (YYYYMMDD)
            end_date: 结束日期 (YYYYMMDD)
            adjust: 复权类型 (qfq/hfq/none)
        """
        try:
            if not start_date:
                start_date = '20200101'
            if not end_date:
                end_date = datetime.now().strftime('%Y%m%d')
            
            logger.info(f"获取 {symbol} 历史行情，周期={period}, 复权={adjust}")
            df = ak.stock_zh_a_hist(
                symbol=symbol,
                period=period,
                start_date=start_date,
                end_date=end_date,
                adjust=adjust
            )
            logger.info(f"获取到 {len(df)} 条历史数据")
            return df
        except Exception as e:
            logger.error(f"获取历史行情失败：{e}")
            return pd.DataFrame()
    
    # ==================== 行业板块 ====================
    
    def get_industry_list(self) -> pd.DataFrame:
        """获取行业板块列表及行情"""
        try:
            logger.info("获取行业板块列表...")
            df = ak.stock_board_industry_name_em()
            logger.info(f"获取到 {len(df)} 个行业板块")
            return df
        except Exception as e:
            logger.error(f"获取行业板块失败：{e}")
            return pd.DataFrame()
    
    def get_industry_cons(self, industry_name: str) -> pd.DataFrame:
        """获取行业成分股"""
        try:
            logger.info(f"获取行业 [{industry_name}] 成分股...")
            df = ak.stock_board_industry_cons_em(symbol=industry_name)
            logger.info(f"获取到 {len(df)} 只成分股")
            return df
        except Exception as e:
            logger.error(f"获取行业成分股失败：{e}")
            return pd.DataFrame()
    
    def get_industry_history(self, industry_name: str, period: str = PERIOD_DAILY) -> pd.DataFrame:
        """获取行业板块历史行情"""
        try:
            logger.info(f"获取行业 [{industry_name}] 历史行情...")
            df = ak.stock_board_industry_hist_em(symbol=industry_name, period=period)
            logger.info(f"获取到 {len(df)} 条历史数据")
            return df
        except Exception as e:
            logger.error(f"获取行业历史行情失败：{e}")
            return pd.DataFrame()
    
    # ==================== 概念板块 ====================
    
    def get_concept_list(self) -> pd.DataFrame:
        """获取概念板块列表及行情"""
        try:
            logger.info("获取概念板块列表...")
            df = ak.stock_board_concept_name_em()
            logger.info(f"获取到 {len(df)} 个概念板块")
            return df
        except Exception as e:
            logger.error(f"获取概念板块失败：{e}")
            return pd.DataFrame()
    
    def get_concept_cons(self, concept_name: str) -> pd.DataFrame:
        """获取概念成分股"""
        try:
            logger.info(f"获取概念 [{concept_name}] 成分股...")
            df = ak.stock_board_concept_cons_em(symbol=concept_name)
            logger.info(f"获取到 {len(df)} 只成分股")
            return df
        except Exception as e:
            logger.error(f"获取概念成分股失败：{e}")
            return pd.DataFrame()
    
    def get_concept_history(self, concept_name: str, period: str = PERIOD_DAILY) -> pd.DataFrame:
        """获取概念板块历史行情"""
        try:
            logger.info(f"获取概念 [{concept_name}] 历史行情...")
            df = ak.stock_board_concept_hist_em(symbol=concept_name, period=period)
            logger.info(f"获取到 {len(df)} 条历史数据")
            return df
        except Exception as e:
            logger.error(f"获取概念历史行情失败：{e}")
            return pd.DataFrame()
    
    # ==================== 财务数据 ====================
    
    def get_financial_indicator(self, symbol: str) -> pd.DataFrame:
        """获取财务指标"""
        try:
            # 确保代码格式正确
            if symbol.startswith('6'):
                code = f'SH{symbol}'
            else:
                code = f'SZ{symbol}'
            
            logger.info(f"获取 {code} 财务指标...")
            df = ak.stock_financial_analysis_indicator(symbol=symbol)
            logger.info(f"获取到 {len(df)} 条财务指标数据")
            return df
        except Exception as e:
            logger.error(f"获取财务指标失败：{e}")
            return pd.DataFrame()
    
    def get_profit_sheet(self, symbol: str) -> pd.DataFrame:
        """获取利润表"""
        try:
            if symbol.startswith('6'):
                code = f'SH{symbol}'
            else:
                code = f'SZ{symbol}'
            
            logger.info(f"获取 {code} 利润表...")
            df = ak.stock_profit_sheet_by_report_em(symbol=code)
            logger.info(f"获取到 {len(df)} 条利润表数据")
            return df
        except Exception as e:
            logger.error(f"获取利润表失败：{e}")
            return pd.DataFrame()
    
    def get_balance_sheet(self, symbol: str) -> pd.DataFrame:
        """获取资产负债表"""
        try:
            if symbol.startswith('6'):
                code = f'SH{symbol}'
            else:
                code = f'SZ{symbol}'
            
            logger.info(f"获取 {code} 资产负债表...")
            df = ak.stock_balance_sheet_by_report_em(symbol=code)
            logger.info(f"获取到 {len(df)} 条资产负债表数据")
            return df
        except Exception as e:
            logger.error(f"获取资产负债表失败：{e}")
            return pd.DataFrame()
    
    def get_cash_flow_sheet(self, symbol: str) -> pd.DataFrame:
        """获取现金流量表"""
        try:
            if symbol.startswith('6'):
                code = f'SH{symbol}'
            else:
                code = f'SZ{symbol}'
            
            logger.info(f"获取 {code} 现金流量表...")
            df = ak.stock_cash_flow_sheet_by_report_em(symbol=code)
            logger.info(f"获取到 {len(df)} 条现金流量表数据")
            return df
        except Exception as e:
            logger.error(f"获取现金流量表失败：{e}")
            return pd.DataFrame()
    
    # ==================== 股东数据 ====================
    
    def get_shareholder_count(self, symbol: str) -> pd.DataFrame:
        """获取股东人数"""
        try:
            if symbol.startswith('6'):
                code = f'SH{symbol}'
            else:
                code = f'SZ{symbol}'
            
            logger.info(f"获取 {code} 股东人数...")
            df = ak.stock_hold_num_cninfo(symbol=code)
            logger.info(f"获取到 {len(df)} 条股东人数数据")
            return df
        except Exception as e:
            logger.error(f"获取股东人数失败：{e}")
            return pd.DataFrame()
    
    def get_top_holders(self, symbol: str) -> pd.DataFrame:
        """获取十大股东"""
        try:
            if symbol.startswith('6'):
                code = f'SH{symbol}'
            else:
                code = f'SZ{symbol}'
            
            logger.info(f"获取 {code} 十大股东...")
            df = ak.stock_hold_rank_detail_info_em(symbol=symbol)
            logger.info(f"获取到 {len(df)} 条股东数据")
            return df
        except Exception as e:
            logger.error(f"获取十大股东失败：{e}")
            return pd.DataFrame()
    
    # ==================== 市场概览 ====================
    
    def get_market_overview(self) -> dict:
        """获取市场概览（上证、深证、创业板指数）"""
        try:
            overview = {}
            
            # 上证指数
            df_sh = ak.stock_zh_index_daily(symbol="sh000001")
            if len(df_sh) > 0:
                last = df_sh.iloc[-1]
                prev = df_sh.iloc[-2] if len(df_sh) > 1 else last
                change = last['close'] - prev['close']
                pct = (change / prev['close']) * 100 if prev['close'] != 0 else 0
                overview['sh'] = {
                    'name': '上证指数',
                    'price': last['close'],
                    'change': change,
                    'pct_chg': pct
                }
            
            # 深证成指
            df_sz = ak.stock_zh_index_daily(symbol="sz399001")
            if len(df_sz) > 0:
                last = df_sz.iloc[-1]
                prev = df_sz.iloc[-2] if len(df_sz) > 1 else last
                change = last['close'] - prev['close']
                pct = (change / prev['close']) * 100 if prev['close'] != 0 else 0
                overview['sz'] = {
                    'name': '深证成指',
                    'price': last['close'],
                    'change': change,
                    'pct_chg': pct
                }
            
            # 创业板指
            df_cyb = ak.stock_zh_index_daily(symbol="sz399006")
            if len(df_cyb) > 0:
                last = df_cyb.iloc[-1]
                prev = df_cyb.iloc[-2] if len(df_cyb) > 1 else last
                change = last['close'] - prev['close']
                pct = (change / prev['close']) * 100 if prev['close'] != 0 else 0
                overview['cyb'] = {
                    'name': '创业板指',
                    'price': last['close'],
                    'change': change,
                    'pct_chg': pct
                }
            
            logger.info("获取市场概览完成")
            return overview
        except Exception as e:
            logger.error(f"获取市场概览失败：{e}")
            return {}
