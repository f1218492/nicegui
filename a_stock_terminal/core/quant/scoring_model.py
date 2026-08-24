"""
五维评分模型
综合评分 = 基本面 30% + 趋势 25% + 估值 20% + 行业景气 15% + 筹码 10%
"""
from typing import Dict, Optional, Any
import logging

logger = logging.getLogger(__name__)


class ScoringModel:
    """股票综合评分模型"""
    
    # 权重配置
    WEIGHTS = {
        'basic': 0.30,      # 基本面
        'trend': 0.25,      # 技术趋势
        'value': 0.20,      # 估值
        'industry': 0.15,   # 行业景气
        'holder': 0.10      # 筹码
    }
    
    def __init__(self):
        pass
    
    def calc_basic_score(self, factors: Dict[str, Any]) -> float:
        """
        计算基本面评分 (0-100)
        
        因子:
        - ROE (30%)
        - 营收增长率 (20%)
        - 净利润增长率 (25%)
        - 毛利率 (15%)
        - 净利率 (10%)
        """
        score = 0
        
        # ROE 评分 (30 分)
        roe = factors.get('roe')
        if roe is not None:
            if roe >= 20:
                score += 30
            elif roe >= 15:
                score += 25
            elif roe >= 10:
                score += 20
            elif roe >= 5:
                score += 15
            else:
                score += 5
        
        # 营收增长率 (20 分)
        rev_growth = factors.get('revenue_growth')
        if rev_growth is not None:
            if rev_growth >= 30:
                score += 20
            elif rev_growth >= 20:
                score += 16
            elif rev_growth >= 10:
                score += 12
            elif rev_growth >= 0:
                score += 8
            else:
                score += 2
        
        # 净利润增长率 (25 分)
        np_growth = factors.get('net_profit_growth')
        if np_growth is not None:
            if np_growth >= 50:
                score += 25
            elif np_growth >= 30:
                score += 20
            elif np_growth >= 20:
                score += 16
            elif np_growth >= 10:
                score += 12
            elif np_growth >= 0:
                score += 6
            else:
                score += 2
        
        # 毛利率 (15 分)
        gross_margin = factors.get('gross_margin')
        if gross_margin is not None:
            if gross_margin >= 50:
                score += 15
            elif gross_margin >= 30:
                score += 12
            elif gross_margin >= 20:
                score += 9
            elif gross_margin >= 10:
                score += 6
            else:
                score += 3
        
        # 净利率 (10 分)
        net_margin = factors.get('net_margin')
        if net_margin is not None:
            if net_margin >= 30:
                score += 10
            elif net_margin >= 20:
                score += 8
            elif net_margin >= 10:
                score += 6
            elif net_margin >= 5:
                score += 4
            else:
                score += 2
        
        return min(100, max(0, score))
    
    def calc_trend_score(self, factors: Dict[str, Any]) -> float:
        """
        计算技术趋势评分 (0-100)
        直接使用因子引擎计算的趋势分数
        """
        trend_score = factors.get('trend_score')
        if trend_score is not None:
            return min(100, max(0, trend_score))
        return 50  # 默认中性分数
    
    def calc_value_score(self, factors: Dict[str, Any]) -> float:
        """
        计算估值评分 (0-100)
        直接使用因子引擎计算的估值分数
        """
        value_score = factors.get('value_score')
        if value_score is not None:
            return min(100, max(0, value_score))
        return 50
    
    def calc_industry_score(self, industry_data: Dict[str, Any] = None) -> float:
        """
        计算行业景气评分 (0-100)
        
        因子:
        - 行业涨跌幅
        - 行业成交额变化
        - 上涨家数占比
        - 行业强度
        """
        if not industry_data:
            return 50
        
        score = 50
        
        # 行业涨跌幅 (40 分)
        change_pct = industry_data.get('change_pct', 0)
        if change_pct > 3:
            score += 40
        elif change_pct > 1:
            score += 30
        elif change_pct > 0:
            score += 20
        elif change_pct > -1:
            score += 10
        elif change_pct > -3:
            score -= 10
        else:
            score -= 20
        
        # 上涨家数占比 (30 分)
        rise_ratio = industry_data.get('rise_ratio', 0.5)
        if rise_ratio > 0.8:
            score += 30
        elif rise_ratio > 0.6:
            score += 20
        elif rise_ratio > 0.4:
            score += 10
        elif rise_ratio < 0.2:
            score -= 20
        
        # 行业强度评分 (30 分)
        industry_strength = industry_data.get('strength_score', 50)
        score += (industry_strength - 50) * 0.3
        
        return min(100, max(0, score))
    
    def calc_holder_score(self, factors: Dict[str, Any]) -> float:
        """
        计算筹码评分 (0-100)
        直接使用因子引擎计算的筹码分数
        """
        holder_score = factors.get('holder_score')
        if holder_score is not None:
            return min(100, max(0, holder_score))
        return 50
    
    def calculate_total_score(
        self,
        factors: Dict[str, Any],
        industry_data: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        计算综合评分
        
        Returns:
            {
                'total_score': 85.5,
                'basic_score': 88,
                'trend_score': 82,
                'value_score': 78,
                'industry_score': 85,
                'holder_score': 90,
                'rating': '★★★★☆'
            }
        """
        basic_score = self.calc_basic_score(factors)
        trend_score = self.calc_trend_score(factors)
        value_score = self.calc_value_score(factors)
        industry_score = self.calc_industry_score(industry_data)
        holder_score = self.calc_holder_score(factors)
        
        # 加权综合评分
        total_score = (
            basic_score * self.WEIGHTS['basic'] +
            trend_score * self.WEIGHTS['trend'] +
            value_score * self.WEIGHTS['value'] +
            industry_score * self.WEIGHTS['industry'] +
            holder_score * self.WEIGHTS['holder']
        )
        
        # 评级
        if total_score >= 90:
            rating = '★★★★★'
        elif total_score >= 80:
            rating = '★★★★☆'
        elif total_score >= 70:
            rating = '★★★☆☆'
        elif total_score >= 60:
            rating = '★★☆☆☆'
        else:
            rating = '★☆☆☆☆'
        
        return {
            'total_score': round(total_score, 2),
            'basic_score': round(basic_score, 2),
            'trend_score': round(trend_score, 2),
            'value_score': round(value_score, 2),
            'industry_score': round(industry_score, 2),
            'holder_score': round(holder_score, 2),
            'rating': rating
        }
    
    def get_rating_stars(self, score: float) -> str:
        """根据分数获取星级"""
        if score >= 90:
            return '★★★★★'
        elif score >= 80:
            return '★★★★☆'
        elif score >= 70:
            return '★★★☆☆'
        elif score >= 60:
            return '★★☆☆☆'
        else:
            return '★☆☆☆☆'


# 全局单例
scoring_model = ScoringModel()
