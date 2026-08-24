"""
因子计算引擎
负责计算各类量化因子：基本面、趋势、估值、筹码
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any
from datetime import datetime, date
import logging

logger = logging.getLogger(__name__)


class FactorEngine:
    """因子计算引擎"""
    
    def __init__(self):
        self.factor_cache: Dict[str, pd.DataFrame] = {}
    
    # ==================== 基本面因子 ====================
    
    def calc_fundamental_factors(self, fin_df: pd.DataFrame) -> Dict[str, float]:
        """
        计算基本面因子
        
        Args:
            fin_df: 财务指标 DataFrame
            
        Returns:
            因子值字典
        """
        if fin_df is None or len(fin_df) == 0:
            return {}
        
        # 取最新一期数据
        latest = fin_df.iloc[-1] if len(fin_df) > 0 else None
        if latest is None:
            return {}
        
        factors = {}
        
        # ROE
        factors['roe'] = latest.get('ROE', 0) or 0
        
        # 营收增长率
        factors['revenue_growth'] = latest.get('营业收入同比增长率', 0) or 0
        
        # 净利润增长率
        factors['net_profit_growth'] = latest.get('归属母公司股东的净利润同比增长率', 0) or 0
        
        # 毛利率
        factors['gross_margin'] = latest.get('销售毛利率', 0) or 0
        
        # 净利率
        factors['net_margin'] = latest.get('销售净利率', 0) or 0
        
        # 资产负债率
        factors['debt_ratio'] = latest.get('资产负债率', 0) or 0
        
        # 每股收益
        factors['eps'] = latest.get('基本每股收益', 0) or 0
        
        logger.debug(f"计算基本面因子完成：{list(factors.keys())}")
        return factors
    
    # ==================== 技术趋势因子 ====================
    
    def calc_trend_factors(self, history_df: pd.DataFrame) -> Dict[str, float]:
        """
        计算技术趋势因子
        
        Args:
            history_df: 历史行情 DataFrame，包含 close/volume 等字段
            
        Returns:
            因子值字典
        """
        if history_df is None or len(history_df) < 60:
            return {}
        
        df = history_df.copy()
        
        # 确保有收盘价字段
        if '收盘' not in df.columns and 'close' not in df.columns:
            return {}
        
        close_col = '收盘' if '收盘' in df.columns else 'close'
        volume_col = '成交量' if '成交量' in df.columns else 'volume'
        
        factors = {}
        
        # 计算均线
        df['ma5'] = df[close_col].rolling(5).mean()
        df['ma20'] = df[close_col].rolling(20).mean()
        df['ma60'] = df[close_col].rolling(60).mean()
        
        latest_close = df[close_col].iloc[-1]
        ma5 = df['ma5'].iloc[-1]
        ma20 = df['ma20'].iloc[-1]
        ma60 = df['ma60'].iloc[-1]
        
        # 均线多头排列评分
        if ma5 > ma20 > ma60:
            factors['ma_alignment'] = 1.0
        elif ma5 > ma20:
            factors['ma_alignment'] = 0.5
        else:
            factors['ma_alignment'] = 0.0
        
        # 股价相对 MA20 位置
        factors['price_vs_ma20'] = (latest_close - ma20) / ma20 * 100 if ma20 > 0 else 0
        
        # 60 日涨跌幅
        price_60d_ago = df[close_col].iloc[-60] if len(df) >= 60 else df[close_col].iloc[0]
        factors['chg_60d'] = (latest_close - price_60d_ago) / price_60d_ago * 100 if price_60d_ago > 0 else 0
        
        # MACD (简化版)
        exp1 = df[close_col].ewm(span=12, adjust=False).mean()
        exp2 = df[close_col].ewm(span=26, adjust=False).mean()
        macd_line = exp1 - exp2
        signal_line = macd_line.ewm(span=9, adjust=False).mean()
        macd_hist = macd_line - signal_line
        
        factors['macd'] = macd_line.iloc[-1]
        factors['macd_signal'] = signal_line.iloc[-1]
        factors['macd_hist'] = macd_hist.iloc[-1]
        
        # RSI (14 日)
        delta = df[close_col].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        factors['rsi'] = rsi.iloc[-1] if not pd.isna(rsi.iloc[-1]) else 50
        
        # 成交量变化
        vol_ma20 = df[volume_col].rolling(20).mean()
        latest_vol = df[volume_col].iloc[-1]
        avg_vol = vol_ma20.iloc[-1]
        factors['vol_ratio'] = latest_vol / avg_vol if avg_vol > 0 else 1
        
        logger.debug(f"计算趋势因子完成：{list(factors.keys())}")
        return factors
    
    # ==================== 估值因子 ====================
    
    def calc_valuation_factors(self, quote_df: pd.DataFrame) -> Dict[str, float]:
        """
        计算估值因子
        
        Args:
            quote_df: 实时行情 DataFrame
            
        Returns:
            因子值字典
        """
        if quote_df is None or len(quote_df) == 0:
            return {}
        
        factors = {}
        
        # PE
        pe_col = '市盈率 - 动态' if '市盈率 - 动态' in quote_df.columns else 'pe_ratio'
        factors['pe'] = quote_df.get(pe_col, 0) or 0
        
        # PB
        pb_col = '市净率' if '市净率' in quote_df.columns else 'pb_ratio'
        factors['pb'] = quote_df.get(pb_col, 0) or 0
        
        # 市值
        mv_col = '总市值' if '总市值' in quote_df.columns else 'total_mv'
        factors['market_cap'] = quote_df.get(mv_col, 0) or 0
        
        # PEG (简化估算)
        # 需要结合增长率，这里先留空
        factors['peg'] = 0
        
        logger.debug(f"计算估值因子完成：{list(factors.keys())}")
        return factors
    
    # ==================== 筹码因子 ====================
    
    def calc_chip_factors(self, shareholder_df: pd.DataFrame) -> Dict[str, float]:
        """
        计算筹码因子
        
        Args:
            shareholder_df: 股东人数 DataFrame
            
        Returns:
            因子值字典
        """
        if shareholder_df is None or len(shareholder_df) < 2:
            return {}
        
        factors = {}
        
        # 最新股东人数
        latest = shareholder_df.iloc[-1]
        holder_col = '股东户数' if '股东户数' in shareholder_df.columns else 'holder_count'
        factors['holder_count'] = latest.get(holder_col, 0) or 0
        
        # 股东人数环比变化
        if len(shareholder_df) >= 2:
            prev = shareholder_df.iloc[-2]
            current = latest.get(holder_col, 0) or 0
            previous = prev.get(holder_col, 0) or 0
            change_ratio = (current - previous) / previous * 100 if previous > 0 else 0
            factors['holder_change_ratio'] = change_ratio
            
            # 连续下降期数
            consecutive_decline = 0
            for i in range(len(shareholder_df) - 1, 0, -1):
                curr = shareholder_df.iloc[i].get(holder_col, 0) or 0
                prev_val = shareholder_df.iloc[i-1].get(holder_col, 0) or 0
                if curr < prev_val:
                    consecutive_decline += 1
                else:
                    break
            factors['consecutive_decline'] = consecutive_decline
        else:
            factors['holder_change_ratio'] = 0
            factors['consecutive_decline'] = 0
        
        # 人均持股 (如果有流通股本数据)
        avg_hold_col = '人均流通股' if '人均流通股' in shareholder_df.columns else 'avg_hold'
        factors['avg_hold'] = latest.get(avg_hold_col, 0) or 0
        
        logger.debug(f"计算筹码因子完成：{list(factors.keys())}")
        return factors
    
    # ==================== 综合计算 ====================
    
    def calc_all_factors(
        self,
        fin_df: Optional[pd.DataFrame] = None,
        history_df: Optional[pd.DataFrame] = None,
        quote_df: Optional[pd.DataFrame] = None,
        shareholder_df: Optional[pd.DataFrame] = None
    ) -> Dict[str, Any]:
        """
        计算所有因子
        
        Returns:
            包含所有因子的字典
        """
        result = {
            'calc_time': datetime.now().isoformat(),
            'fundamental': self.calc_fundamental_factors(fin_df) if fin_df is not None else {},
            'trend': self.calc_trend_factors(history_df) if history_df is not None else {},
            'valuation': self.calc_valuation_factors(quote_df) if quote_df is not None else {},
            'chip': self.calc_chip_factors(shareholder_df) if shareholder_df is not None else {},
        }
        
        logger.info("完成所有因子计算")
        return result
