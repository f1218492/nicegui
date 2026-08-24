"""
股票综合评分模型
五维评分体系：基本面 30% + 趋势 25% + 估值 20% + 行业 15% + 筹码 10%
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from config.settings import settings
import logging

logger = logging.getLogger(__name__)


class ScoringModel:
    """股票综合评分模型"""
    
    def __init__(self, weights: Optional[Dict[str, float]] = None):
        self.weights = weights or settings.scoring_weights
    
    def _normalize_score(self, value: float, min_val: float, max_val: float, 
                         reverse: bool = False) -> float:
        """
        将指标值标准化为 0-100 分
        
        Args:
            value: 原始值
            min_val: 最小值参考
            max_val: 最大值参考
            reverse: 是否反向评分 (越小越好)
        """
        if max_val == min_val:
            return 50.0
        
        if reverse:
            # 反向评分：值越小分数越高
            score = 100 * (max_val - value) / (max_val - min_val)
        else:
            # 正向评分：值越大分数越高
            score = 100 * (value - min_val) / (max_val - min_val)
        
        # 限制在 0-100 范围
        return max(0, min(100, score))
    
    def score_fundamental(self, factors: Dict[str, float]) -> float:
        """
        基本面评分 (0-100)
        
        因子：ROE、营收增长、净利润增长、毛利率、净利率
        """
        if not factors:
            return 50.0
        
        scores = []
        weights = []
        
        # ROE 评分 (权重 30%)
        roe = factors.get('roe', 0)
        roe_score = self._normalize_score(roe, -20, 30)
        scores.append(roe_score)
        weights.append(0.30)
        
        # 营收增长率 (权重 20%)
        rev_growth = factors.get('revenue_growth', 0)
        rev_score = self._normalize_score(rev_growth, -30, 50)
        scores.append(rev_score)
        weights.append(0.20)
        
        # 净利润增长率 (权重 25%)
        net_growth = factors.get('net_profit_growth', 0)
        net_score = self._normalize_score(net_growth, -50, 100)
        scores.append(net_score)
        weights.append(0.25)
        
        # 毛利率 (权重 15%)
        gross_margin = factors.get('gross_margin', 0)
        margin_score = self._normalize_score(gross_margin, 0, 60)
        scores.append(margin_score)
        weights.append(0.15)
        
        # 净利率 (权重 10%)
        net_margin = factors.get('net_margin', 0)
        net_margin_score = self._normalize_score(net_margin, -20, 40)
        scores.append(net_margin_score)
        weights.append(0.10)
        
        # 加权平均
        total_score = sum(s * w for s, w in zip(scores, weights))
        return round(total_score, 2)
    
    def score_trend(self, factors: Dict[str, float]) -> float:
        """
        技术趋势评分 (0-100)
        
        因子：均线排列、MACD、RSI、成交量
        """
        if not factors:
            return 50.0
        
        scores = []
        weights = []
        
        # 均线排列 (权重 25%)
        ma_align = factors.get('ma_alignment', 0.5)
        scores.append(ma_align * 100)
        weights.append(0.25)
        
        # 股价相对 MA20 (权重 20%)
        price_vs_ma = factors.get('price_vs_ma20', 0)
        price_score = self._normalize_score(price_vs_ma, -20, 20)
        scores.append(price_score)
        weights.append(0.20)
        
        # 60 日涨跌幅 (权重 20%)
        chg_60d = factors.get('chg_60d', 0)
        chg_score = self._normalize_score(chg_60d, -30, 50)
        scores.append(chg_score)
        weights.append(0.20)
        
        # MACD 柱状图 (权重 20%)
        macd_hist = factors.get('macd_hist', 0)
        macd_score = 60 if macd_hist > 0 else 40  # 简化处理
        scores.append(macd_score)
        weights.append(0.20)
        
        # RSI (权重 15%)
        rsi = factors.get('rsi', 50)
        # RSI 在 40-70 之间较好
        if 40 <= rsi <= 70:
            rsi_score = 80
        elif rsi < 40:
            rsi_score = 40 + rsi
        else:
            rsi_score = 100 - (rsi - 70)
        scores.append(max(0, min(100, rsi_score)))
        weights.append(0.15)
        
        total_score = sum(s * w for s, w in zip(scores, weights))
        return round(total_score, 2)
    
    def score_valuation(self, factors: Dict[str, float]) -> float:
        """
        估值评分 (0-100)
        越低估值分数越高
        """
        if not factors:
            return 50.0
        
        scores = []
        weights = []
        
        # PE 评分 (权重 40%) - 反向
        pe = factors.get('pe', 30)
        pe_score = self._normalize_score(pe, 0, 80, reverse=True)
        scores.append(pe_score)
        weights.append(0.40)
        
        # PB 评分 (权重 30%) - 反向
        pb = factors.get('pb', 3)
        pb_score = self._normalize_score(pb, 0, 10, reverse=True)
        scores.append(pb_score)
        weights.append(0.30)
        
        # 市值适中评分 (权重 30%)
        # 50 亿 -500 亿 得分最高
        market_cap = factors.get('market_cap', 100) / 1e8  # 转换为亿
        if 50 <= market_cap <= 500:
            cap_score = 90
        elif market_cap < 50:
            cap_score = 50 + market_cap
        else:
            cap_score = max(40, 90 - (market_cap - 500) / 100)
        scores.append(min(100, cap_score))
        weights.append(0.30)
        
        total_score = sum(s * w for s, w in zip(scores, weights))
        return round(total_score, 2)
    
    def score_chip(self, factors: Dict[str, float]) -> float:
        """
        筹码评分 (0-100)
        股东人数下降、集中度提升得分高
        """
        if not factors:
            return 50.0
        
        scores = []
        weights = []
        
        # 股东人数变化 (权重 50%) - 下降为好
        change_ratio = factors.get('holder_change_ratio', 0)
        # 下降 10% 得 90 分，上升 10% 得 30 分
        chip_score = 60 - change_ratio * 3
        chip_score = max(0, min(100, chip_score))
        scores.append(chip_score)
        weights.append(0.50)
        
        # 连续下降期数 (权重 30%)
        consecutive = factors.get('consecutive_decline', 0)
        consec_score = min(100, consecutive * 25)
        scores.append(consec_score)
        weights.append(0.30)
        
        # 人均持股 (权重 20%) - 越高越好
        avg_hold = factors.get('avg_hold', 0)
        hold_score = min(100, avg_hold / 10000) if avg_hold > 0 else 50
        scores.append(hold_score)
        weights.append(0.20)
        
        total_score = sum(s * w for s, w in zip(scores, weights))
        return round(total_score, 2)
    
    def calc_total_score(
        self,
        fundamental_factors: Dict[str, float],
        trend_factors: Dict[str, float],
        valuation_factors: Dict[str, float],
        chip_factors: Dict[str, float],
        industry_score: float = 50.0
    ) -> Tuple[float, Dict[str, float], str]:
        """
        计算综合评分
        
        Returns:
            (总分，各维度分数字典，评级)
        """
        # 计算各维度评分
        fundamental_score = self.score_fundamental(fundamental_factors)
        trend_score = self.score_trend(trend_factors)
        valuation_score = self.score_valuation(valuation_factors)
        chip_score = self.score_chip(chip_factors)
        
        scores = {
            'fundamental': fundamental_score,
            'trend': trend_score,
            'valuation': valuation_score,
            'industry': industry_score,
            'chip': chip_score,
        }
        
        # 加权计算总分
        total_score = (
            fundamental_score * self.weights['fundamental'] +
            trend_score * self.weights['trend'] +
            valuation_score * self.weights['valuation'] +
            industry_score * self.weights['industry'] +
            chip_score * self.weights['chip']
        )
        
        # 确定评级
        if total_score >= 90:
            rating = '强'
        elif total_score >= 80:
            rating = '较强'
        elif total_score >= 70:
            rating = '中等'
        elif total_score >= 60:
            rating = '较弱'
        else:
            rating = '弱'
        
        return round(total_score, 2), scores, rating
