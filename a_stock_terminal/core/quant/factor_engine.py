"""
量化因子计算引擎
支持基本面、技术趋势、估值、筹码四大类因子
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class FactorEngine:
    """因子计算引擎"""
    
    def __init__(self):
        self.factor_cache: Dict[str, pd.DataFrame] = {}
    
    # ==================== 基本面因子 ====================
    
    def calc_roe(self, net_profit: float, equity: float) -> Optional[float]:
        """计算 ROE"""
        if equity and equity > 0:
            return (net_profit / equity) * 100
        return None
    
    def calc_revenue_growth(self, current_rev: float, prev_rev: float) -> Optional[float]:
        """计算营收增长率"""
        if prev_rev and prev_rev > 0:
            return ((current_rev - prev_rev) / prev_rev) * 100
        return None
    
    def calc_net_profit_growth(self, current_np: float, prev_np: float) -> Optional[float]:
        """计算净利润增长率"""
        if prev_np and prev_np > 0:
            return ((current_np - prev_np) / prev_np) * 100
        return None
    
    def calc_gross_margin(self, revenue: float, cost: float) -> Optional[float]:
        """计算毛利率"""
        if revenue and revenue > 0:
            return ((revenue - cost) / revenue) * 100
        return None
    
    def calc_net_margin(self, net_profit: float, revenue: float) -> Optional[float]:
        """计算净利率"""
        if revenue and revenue > 0:
            return (net_profit / revenue) * 100
        return None
    
    # ==================== 技术趋势因子 ====================
    
    def calc_ma(self, prices: pd.Series, window: int) -> pd.Series:
        """计算移动平均线"""
        return prices.rolling(window=window).mean()
    
    def calc_macd(self, prices: pd.Series) -> tuple:
        """计算 MACD"""
        exp1 = prices.ewm(span=12, adjust=False).mean()
        exp2 = prices.ewm(span=26, adjust=False).mean()
        macd_line = exp1 - exp2
        signal_line = macd_line.ewm(span=9, adjust=False).mean()
        histogram = macd_line - signal_line
        return macd_line, signal_line, histogram
    
    def calc_rsi(self, prices: pd.Series, window: int = 14) -> pd.Series:
        """计算 RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def calc_trend_score(self, df: pd.DataFrame) -> Optional[float]:
        """
        计算趋势评分 (0-100)
        基于均线排列、MACD、RSI 等
        """
        if len(df) < 60:
            return None
        
        prices = df['close'] if 'close' in df.columns else df['收盘']
        
        # 均线
        ma5 = self.calc_ma(prices, 5).iloc[-1]
        ma20 = self.calc_ma(prices, 20).iloc[-1]
        ma60 = self.calc_ma(prices, 60).iloc[-1]
        current_price = prices.iloc[-1]
        
        score = 0
        
        # 均线多头排列 (30 分)
        if ma5 > ma20 > ma60:
            score += 30
        elif ma5 > ma20:
            score += 15
        
        # 价格在 MA20 上方 (20 分)
        if current_price > ma20:
            score += 20
        
        # MACD 金叉 (25 分)
        macd, signal, hist = self.calc_macd(prices)
        if macd.iloc[-1] > signal.iloc[-1]:
            score += 25
        
        # RSI 适中 (25 分)
        rsi = self.calc_rsi(prices).iloc[-1]
        if 40 <= rsi <= 70:
            score += 25
        elif 30 <= rsi < 40 or 70 < rsi <= 80:
            score += 15
        
        return min(100, max(0, score))
    
    # ==================== 估值因子 ====================
    
    def calc_pe_score(self, pe: float, industry_pe: float = None) -> Optional[float]:
        """
        计算 PE 评分 (0-100)
        PE 越低分数越高，但负值或过高则低分
        """
        if pe is None or pe < 0:
            return 20
        
        if pe > 100:
            return 10
        
        # PE 在 0-10 之间得高分
        if pe <= 10:
            base_score = 100
        elif pe <= 20:
            base_score = 80
        elif pe <= 30:
            base_score = 60
        elif pe <= 50:
            base_score = 40
        else:
            base_score = 20
        
        # 如果知道行业 PE，进行相对估值调整
        if industry_pe and industry_pe > 0:
            relative_pe = pe / industry_pe
            if relative_pe < 0.8:  # 低于行业 20%
                base_score = min(100, base_score + 15)
            elif relative_pe > 1.2:  # 高于行业 20%
                base_score = max(0, base_score - 15)
        
        return base_score
    
    def calc_pb_score(self, pb: float) -> Optional[float]:
        """计算 PB 评分"""
        if pb is None or pb < 0:
            return 30
        
        if pb <= 1:
            return 100
        elif pb <= 2:
            return 80
        elif pb <= 3:
            return 60
        elif pb <= 5:
            return 40
        else:
            return 20
    
    def calc_value_score(self, pe: float, pb: float, market_cap: float = None) -> Optional[float]:
        """
        计算综合估值评分
        PE 权重 50%, PB 权重 30%, 市值适中 20%
        """
        pe_score = self.calc_pe_score(pe) or 50
        pb_score = self.calc_pb_score(pb) or 50
        
        # 市值适中评分 (避免过大或过小)
        cap_score = 50
        if market_cap:
            if 100e8 <= market_cap <= 1000e8:  # 100 亿 -1000 亿
                cap_score = 100
            elif 50e8 <= market_cap < 100e8 or 1000e8 < market_cap <= 2000e8:
                cap_score = 70
        
        total = pe_score * 0.5 + pb_score * 0.3 + cap_score * 0.2
        return min(100, max(0, total))
    
    # ==================== 筹码因子 ====================
    
    def calc_holder_score(self, holder_changes: List[float]) -> Optional[float]:
        """
        计算股东筹码评分
        基于股东人数变化趋势
        """
        if not holder_changes or len(holder_changes) == 0:
            return 50
        
        score = 50
        
        # 最近一期变化
        latest_change = holder_changes[0]
        if latest_change < -10:  # 股东人数减少超过 10%
            score += 30
        elif latest_change < -5:
            score += 20
        elif latest_change < 0:
            score += 10
        elif latest_change > 10:
            score -= 30
        elif latest_change > 5:
            score -= 20
        
        # 连续变化趋势
        if len(holder_changes) >= 2:
            consecutive_decrease = all(c < 0 for c in holder_changes[:3])
            if consecutive_decrease:
                score += 20
        
        return min(100, max(0, score))
    
    # ==================== 综合因子计算 ====================
    
    def calculate_all_factors(
        self,
        stock_data: Dict[str, Any],
        daily_df: pd.DataFrame = None,
        financial_data: Dict[str, Any] = None,
        holder_changes: List[float] = None
    ) -> Dict[str, float]:
        """
        计算所有因子并返回字典
        
        Returns:
            {
                'roe': ...,
                'revenue_growth': ...,
                'net_profit_growth': ...,
                'gross_margin': ...,
                'trend_score': ...,
                'pe_score': ...,
                'pb_score': ...,
                'value_score': ...,
                'holder_score': ...
            }
        """
        factors = {}
        
        # 基本面因子
        if financial_data:
            factors['roe'] = financial_data.get('roe')
            factors['revenue_growth'] = financial_data.get('revenue_growth')
            factors['net_profit_growth'] = financial_data.get('net_profit_growth')
            factors['gross_margin'] = financial_data.get('gross_margin')
            factors['net_margin'] = financial_data.get('net_margin')
        
        # 技术趋势因子
        if daily_df is not None and len(daily_df) > 0:
            factors['trend_score'] = self.calc_trend_score(daily_df)
        
        # 估值因子
        pe = stock_data.get('pe_ratio')
        pb = stock_data.get('pb_ratio')
        mv = stock_data.get('total_mv')
        factors['value_score'] = self.calc_value_score(pe, pb, mv)
        
        # 筹码因子
        if holder_changes:
            factors['holder_score'] = self.calc_holder_score(holder_changes)
        
        return factors


# 全局单例
factor_engine = FactorEngine()
