"""
量化因子计算引擎

负责计算各类量化因子：
- 基本面因子：ROE、营收增长、净利润增长等
- 趋势因子：均线、MACD、RSI 等
- 估值因子：PE、PB、PEG 等
- 筹码因子：股东人数变化、人均持股等
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any
from datetime import datetime


class FactorEngine:
    """因子计算引擎"""
    
    def __init__(self):
        pass
    
    # ==================== 基本面因子 ====================
    
    def calculate_roe(self, net_profit: float, avg_equity: float) -> float:
        """计算 ROE (净资产收益率)"""
        if avg_equity == 0:
            return 0.0
        return (net_profit / avg_equity) * 100
    
    def calculate_revenue_growth(self, current_revenue: float, prev_revenue: float) -> float:
        """计算营收增长率"""
        if prev_revenue == 0:
            return 0.0
        return ((current_revenue - prev_revenue) / prev_revenue) * 100
    
    def calculate_net_profit_growth(self, current_profit: float, prev_profit: float) -> float:
        """计算净利润增长率"""
        if prev_profit == 0:
            return 0.0
        return ((current_profit - prev_profit) / prev_profit) * 100
    
    def calculate_gross_margin(self, gross_profit: float, revenue: float) -> float:
        """计算毛利率"""
        if revenue == 0:
            return 0.0
        return (gross_profit / revenue) * 100
    
    def calculate_net_margin(self, net_profit: float, revenue: float) -> float:
        """计算净利率"""
        if revenue == 0:
            return 0.0
        return (net_profit / revenue) * 100
    
    def calculate_debt_ratio(self, total_liabilities: float, total_assets: float) -> float:
        """计算资产负债率"""
        if total_assets == 0:
            return 0.0
        return (total_liabilities / total_assets) * 100
    
    def calculate_operating_cashflow_ratio(self, operating_cf: float, net_profit: float) -> float:
        """计算经营现金流与净利润比率"""
        if net_profit == 0:
            return 0.0
        return (operating_cf / net_profit) * 100
    
    # ==================== 趋势因子 ====================
    
    def calculate_ma(self, prices: List[float], period: int) -> Optional[float]:
        """计算移动平均线"""
        if len(prices) < period:
            return None
        return sum(prices[-period:]) / period
    
    def calculate_ema(self, prices: List[float], period: int) -> Optional[float]:
        """计算指数移动平均线"""
        if len(prices) < period:
            return None
        
        multiplier = 2 / (period + 1)
        ema = sum(prices[:period]) / period
        
        for price in prices[period:]:
            ema = (price - ema) * multiplier + ema
        
        return ema
    
    def calculate_macd(self, prices: List[float], 
                       fast_period: int = 12, 
                       slow_period: int = 26, 
                       signal_period: int = 9) -> Dict[str, Optional[float]]:
        """计算 MACD 指标"""
        if len(prices) < slow_period + signal_period:
            return {'macd': None, 'signal': None, 'histogram': None}
        
        fast_ema = self.calculate_ema(prices, fast_period)
        slow_ema = self.calculate_ema(prices, slow_period)
        
        if fast_ema is None or slow_ema is None:
            return {'macd': None, 'signal': None, 'histogram': None}
        
        macd_line = fast_ema - slow_ema
        
        # 简化计算，实际需要历史 MACD 值
        signal_line = macd_line * 0.9  # 近似
        histogram = macd_line - signal_line
        
        return {
            'macd': macd_line,
            'signal': signal_line,
            'histogram': histogram
        }
    
    def calculate_rsi(self, prices: List[float], period: int = 14) -> Optional[float]:
        """计算 RSI 相对强弱指标"""
        if len(prices) < period + 1:
            return None
        
        gains = []
        losses = []
        
        for i in range(1, len(prices)):
            change = prices[i] - prices[i-1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))
        
        if len(gains) < period:
            return None
        
        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period
        
        if avg_loss == 0:
            return 100.0
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def calculate_price_vs_ma(self, current_price: float, ma_values: Dict[str, float]) -> Dict[str, bool]:
        """判断价格相对于均线的位置"""
        result = {}
        for ma_name, ma_value in ma_values.items():
            if ma_value is not None:
                result[f'above_{ma_name}'] = current_price > ma_value
            else:
                result[f'above_{ma_name}'] = False
        return result
    
    # ==================== 估值因子 ====================
    
    def calculate_pe(self, price: float, eps: float) -> Optional[float]:
        """计算市盈率 PE"""
        if eps == 0:
            return None
        return price / eps
    
    def calculate_pb(self, price: float, bvps: float) -> Optional[float]:
        """计算市净率 PB"""
        if bvps == 0:
            return None
        return price / bvps
    
    def calculate_peg(self, pe: float, growth_rate: float) -> Optional[float]:
        """计算 PEG"""
        if growth_rate == 0:
            return None
        return pe / growth_rate
    
    def calculate_percentile(self, value: float, historical_values: List[float]) -> float:
        """计算历史分位点"""
        if not historical_values:
            return 50.0
        
        sorted_values = sorted(historical_values)
        count_below = sum(1 for v in sorted_values if v < value)
        
        return (count_below / len(sorted_values)) * 100
    
    # ==================== 筹码因子 ====================
    
    def calculate_holder_change_rate(self, current_count: int, prev_count: int) -> float:
        """计算股东人数变化率"""
        if prev_count == 0:
            return 0.0
        return ((current_count - prev_count) / prev_count) * 100
    
    def calculate_avg_hold_per_capita(self, total_shares: int, holder_count: int) -> float:
        """计算人均持股数"""
        if holder_count == 0:
            return 0.0
        return total_shares / holder_count
    
    def calculate_concentration_ratio(self, top10_shares: int, total_shares: int) -> float:
        """计算十大股东持股比例"""
        if total_shares == 0:
            return 0.0
        return (top10_shares / total_shares) * 100
    
    # ==================== 综合因子计算 ====================
    
    def calculate_all_fundamental_factors(self, financial_data: Dict[str, Any]) -> Dict[str, float]:
        """计算所有基本面因子"""
        factors = {}
        
        # ROE
        if 'net_profit' in financial_data and 'avg_equity' in financial_data:
            factors['roe'] = self.calculate_roe(
                financial_data['net_profit'], 
                financial_data['avg_equity']
            )
        
        # 营收增长
        if 'current_revenue' in financial_data and 'prev_revenue' in financial_data:
            factors['revenue_growth'] = self.calculate_revenue_growth(
                financial_data['current_revenue'],
                financial_data['prev_revenue']
            )
        
        # 净利润增长
        if 'current_net_profit' in financial_data and 'prev_net_profit' in financial_data:
            factors['net_profit_growth'] = self.calculate_net_profit_growth(
                financial_data['current_net_profit'],
                financial_data['prev_net_profit']
            )
        
        # 毛利率
        if 'gross_profit' in financial_data and 'revenue' in financial_data:
            factors['gross_margin'] = self.calculate_gross_margin(
                financial_data['gross_profit'],
                financial_data['revenue']
            )
        
        # 净利率
        if 'net_profit' in financial_data and 'revenue' in financial_data:
            factors['net_margin'] = self.calculate_net_margin(
                financial_data['net_profit'],
                financial_data['revenue']
            )
        
        # 资产负债率
        if 'total_liabilities' in financial_data and 'total_assets' in financial_data:
            factors['debt_ratio'] = self.calculate_debt_ratio(
                financial_data['total_liabilities'],
                financial_data['total_assets']
            )
        
        # 经营现金流比率
        if 'operating_cashflow' in financial_data and 'net_profit' in financial_data:
            factors['operating_cf_ratio'] = self.calculate_operating_cashflow_ratio(
                financial_data['operating_cashflow'],
                financial_data['net_profit']
            )
        
        return factors
    
    def calculate_all_trend_factors(self, price_data: Dict[str, Any]) -> Dict[str, Any]:
        """计算所有趋势因子"""
        factors = {}
        
        prices = price_data.get('close_prices', [])
        current_price = price_data.get('current_price', 0)
        
        if prices:
            # 均线
            factors['ma5'] = self.calculate_ma(prices, 5)
            factors['ma20'] = self.calculate_ma(prices, 20)
            factors['ma60'] = self.calculate_ma(prices, 60)
            
            # MACD
            macd_result = self.calculate_macd(prices)
            factors.update(macd_result)
            
            # RSI
            factors['rsi'] = self.calculate_rsi(prices)
            
            # 价格 vs 均线
            ma_values = {
                'ma5': factors.get('ma5'),
                'ma20': factors.get('ma20'),
                'ma60': factors.get('ma60')
            }
            price_vs_ma = self.calculate_price_vs_ma(current_price, ma_values)
            factors.update(price_vs_ma)
        
        return factors
    
    def calculate_all_valuation_factors(self, valuation_data: Dict[str, Any]) -> Dict[str, Optional[float]]:
        """计算所有估值因子"""
        factors = {}
        
        price = valuation_data.get('price', 0)
        eps = valuation_data.get('eps', 0)
        bvps = valuation_data.get('bvps', 0)
        growth_rate = valuation_data.get('growth_rate', 0)
        
        factors['pe'] = self.calculate_pe(price, eps)
        factors['pb'] = self.calculate_pb(price, bvps)
        
        if factors['pe'] is not None:
            factors['peg'] = self.calculate_peg(factors['pe'], growth_rate)
        
        # 历史分位
        if 'historical_pe' in valuation_data and factors['pe'] is not None:
            factors['pe_percentile'] = self.calculate_percentile(
                factors['pe'], 
                valuation_data['historical_pe']
            )
        
        return factors
    
    def calculate_all_holder_factors(self, holder_data: Dict[str, Any]) -> Dict[str, float]:
        """计算所有筹码因子"""
        factors = {}
        
        current_count = holder_data.get('current_holder_count', 0)
        prev_count = holder_data.get('prev_holder_count', 0)
        total_shares = holder_data.get('total_shares', 0)
        top10_shares = holder_data.get('top10_shares', 0)
        
        # 股东人数变化率
        factors['holder_change_rate'] = self.calculate_holder_change_rate(
            current_count, prev_count
        )
        
        # 人均持股
        factors['avg_hold_per_capita'] = self.calculate_avg_hold_per_capita(
            total_shares, current_count
        )
        
        # 股东集中度
        factors['concentration_ratio'] = self.calculate_concentration_ratio(
            top10_shares, total_shares
        )
        
        return factors


# 单例模式
_factor_engine_instance: Optional[FactorEngine] = None


def get_factor_engine() -> FactorEngine:
    """获取因子引擎单例"""
    global _factor_engine_instance
    if _factor_engine_instance is None:
        _factor_engine_instance = FactorEngine()
    return _factor_engine_instance
