"""
量化评分模型

基于因子计算结果，对股票进行综合评分：
- 基本面评分 (30%)
- 趋势评分 (25%)
- 估值评分 (20%)
- 行业景气评分 (15%)
- 筹码评分 (10%)
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum


class StockRating(Enum):
    """股票评级"""
    STRONG_BUY = "强烈推荐"  # 90-100
    BUY = "推荐"  # 80-89
    HOLD = "持有"  # 70-79
    REDUCE = "减持"  # 60-69
    SELL = "卖出"  # <60


@dataclass
class ScoreResult:
    """评分结果"""
    stock_code: str
    stock_name: str
    total_score: float  # 综合评分 (0-100)
    fundamental_score: float  # 基本面评分
    trend_score: float  # 趋势评分
    valuation_score: float  # 估值评分
    industry_score: float  # 行业评分
    holder_score: float  # 筹码评分
    rating: StockRating  # 评级
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'stock_code': self.stock_code,
            'stock_name': self.stock_name,
            'total_score': round(self.total_score, 2),
            'fundamental_score': round(self.fundamental_score, 2),
            'trend_score': round(self.trend_score, 2),
            'valuation_score': round(self.valuation_score, 2),
            'industry_score': round(self.industry_score, 2),
            'holder_score': round(self.holder_score, 2),
            'rating': self.rating.value
        }


class ScoringModel:
    """量化评分模型"""
    
    # 权重配置
    DEFAULT_WEIGHTS = {
        'fundamental': 0.30,  # 基本面 30%
        'trend': 0.25,        # 趋势 25%
        'valuation': 0.20,    # 估值 20%
        'industry': 0.15,     # 行业 15%
        'holder': 0.10        # 筹码 10%
    }
    
    def __init__(self, weights: Optional[Dict[str, float]] = None):
        """
        初始化评分模型
        
        Args:
            weights: 权重配置，默认使用 DEFAULT_WEIGHTS
        """
        self.weights = weights or self.DEFAULT_WEIGHTS.copy()
        self._validate_weights()
    
    def _validate_weights(self):
        """验证权重和是否为 1"""
        total = sum(self.weights.values())
        if abs(total - 1.0) > 0.01:
            raise ValueError(f"权重总和必须为 1，当前为{total}")
    
    def set_weight(self, factor: str, weight: float):
        """设置单个因子权重"""
        if factor not in self.weights:
            raise ValueError(f"未知因子：{factor}")
        
        self.weights[factor] = weight
        
        # 重新归一化
        total = sum(self.weights.values())
        for key in self.weights:
            self.weights[key] /= total
    
    # ==================== 各维度评分方法 ====================
    
    def score_fundamental(self, factors: Dict[str, Any]) -> float:
        """
        基本面评分 (0-100)
        
        因子包括:
        - ROE (25%)
        - 营收增长率 (15%)
        - 净利润增长率 (20%)
        - 毛利率 (15%)
        - 净利率 (10%)
        - 资产负债率 (10%)
        - 经营现金流比率 (5%)
        """
        score = 0.0
        
        # ROE 评分 (25%) - ROE>15% 得满分
        roe = factors.get('roe', 0)
        roe_score = min(100, roe / 15 * 100) if roe > 0 else 0
        score += roe_score * 0.25
        
        # 营收增长率 (15%) - 增长>20% 得满分
        revenue_growth = factors.get('revenue_growth', 0)
        growth_score = min(100, revenue_growth / 20 * 100) if revenue_growth > 0 else 0
        score += growth_score * 0.15
        
        # 净利润增长率 (20%) - 增长>25% 得满分
        net_profit_growth = factors.get('net_profit_growth', 0)
        profit_growth_score = min(100, net_profit_growth / 25 * 100) if net_profit_growth > 0 else 0
        score += profit_growth_score * 0.20
        
        # 毛利率 (15%) - >40% 得满分
        gross_margin = factors.get('gross_margin', 0)
        margin_score = min(100, gross_margin / 40 * 100) if gross_margin > 0 else 0
        score += margin_score * 0.15
        
        # 净利率 (10%) - >20% 得满分
        net_margin = factors.get('net_margin', 0)
        net_margin_score = min(100, net_margin / 20 * 100) if net_margin > 0 else 0
        score += net_margin_score * 0.10
        
        # 资产负债率 (10%) - <50% 得满分，越高分数越低
        debt_ratio = factors.get('debt_ratio', 100)
        debt_score = max(0, 100 - debt_ratio) if debt_ratio < 100 else 0
        score += debt_score * 0.10
        
        # 经营现金流比率 (5%) - >100% 得满分
        cf_ratio = factors.get('operating_cf_ratio', 0)
        cf_score = min(100, cf_ratio / 100 * 100) if cf_ratio > 0 else 0
        score += cf_score * 0.05
        
        return min(100, max(0, score))
    
    def score_trend(self, factors: Dict[str, Any]) -> float:
        """
        趋势评分 (0-100)
        
        因子包括:
        - MA5/MA20/MA60 排列 (30%)
        - MACD (20%)
        - RSI (20%)
        - 成交量变化 (15%)
        - 相对强度 (15%)
        """
        score = 0.0
        
        # 均线排列 (30%)
        above_ma5 = factors.get('above_ma5', False)
        above_ma20 = factors.get('above_ma20', False)
        above_ma60 = factors.get('above_ma60', False)
        
        ma_score = 0
        if above_ma60:
            ma_score += 40
        if above_ma20:
            ma_score += 30
        if above_ma5:
            ma_score += 30
        score += ma_score * 0.30
        
        # MACD (20%)
        macd_histogram = factors.get('histogram', 0)
        macd_score = 100 if macd_histogram and macd_histogram > 0 else 0
        score += macd_score * 0.20
        
        # RSI (20%) - 50-70 为最佳区间
        rsi = factors.get('rsi', 50)
        if rsi is None:
            rsi = 50
        if 50 <= rsi <= 70:
            rsi_score = 100
        elif rsi < 50:
            rsi_score = rsi * 2
        else:
            rsi_score = max(0, 100 - (rsi - 70) * 2)
        score += rsi_score * 0.20
        
        # 成交量变化 (15%) - 简化处理
        volume_change = factors.get('volume_change', 0)
        volume_score = min(100, 50 + volume_change) if volume_change > -50 else 0
        score += volume_score * 0.15
        
        # 相对强度 (15%) - 简化处理
        relative_strength = factors.get('relative_strength', 0)
        strength_score = min(100, 50 + relative_strength)
        score += strength_score * 0.15
        
        return min(100, max(0, score))
    
    def score_valuation(self, factors: Dict[str, Any], 
                        industry_pe: float = 0,
                        industry_pb: float = 0) -> float:
        """
        估值评分 (0-100)
        
        因子包括:
        - PE 绝对值 (25%)
        - PB 绝对值 (15%)
        - PEG (20%)
        - PE 历史分位 (20%)
        - PE 行业分位 (20%)
        """
        score = 0.0
        
        # PE 评分 (25%) - PE<15 得满分，PE>50 得 0 分
        pe = factors.get('pe')
        if pe is not None and pe > 0:
            if pe < 15:
                pe_score = 100
            elif pe > 50:
                pe_score = 0
            else:
                pe_score = 100 - (pe - 15) / 35 * 100
            score += pe_score * 0.25
        else:
            score += 50 * 0.25  # 无数据给平均分
        
        # PB 评分 (15%) - PB<2 得满分，PB>5 得 0 分
        pb = factors.get('pb')
        if pb is not None and pb > 0:
            if pb < 2:
                pb_score = 100
            elif pb > 5:
                pb_score = 0
            else:
                pb_score = 100 - (pb - 2) / 3 * 100
            score += pb_score * 0.15
        else:
            score += 50 * 0.15
        
        # PEG 评分 (20%) - PEG<1 得满分，PEG>2 得 0 分
        peg = factors.get('peg')
        if peg is not None and peg > 0:
            if peg < 1:
                peg_score = 100
            elif peg > 2:
                peg_score = 0
            else:
                peg_score = 100 - (peg - 1) * 100
            score += peg_score * 0.20
        else:
            score += 50 * 0.20
        
        # PE 历史分位 (20%) - 分位<30% 得满分
        pe_percentile = factors.get('pe_percentile', 50)
        if pe_percentile < 30:
            pe_hist_score = 100
        elif pe_percentile > 70:
            pe_hist_score = max(0, 100 - (pe_percentile - 70) * 2.5)
        else:
            pe_hist_score = 100 - (pe_percentile - 30) * 1.25
        score += pe_hist_score * 0.20
        
        # PE 行业分位 (20%) - 低于行业平均得高分
        if industry_pe > 0 and pe is not None and pe > 0:
            pe_industry_ratio = pe / industry_pe
            if pe_industry_ratio < 0.8:
                pe_industry_score = 100
            elif pe_industry_ratio > 1.5:
                pe_industry_score = 0
            else:
                pe_industry_score = 100 - (pe_industry_ratio - 0.8) / 0.7 * 100
            score += pe_industry_score * 0.20
        else:
            score += 50 * 0.20
        
        return min(100, max(0, score))
    
    def score_industry(self, industry_data: Dict[str, Any]) -> float:
        """
        行业景气评分 (0-100)
        
        因子包括:
        - 行业指数趋势 (30%)
        - 行业成交额变化 (25%)
        - 行业整体涨幅 (25%)
        - 行业内上涨家数占比 (20%)
        """
        score = 0.0
        
        # 行业指数趋势 (30%)
        industry_trend = industry_data.get('trend', 0)
        trend_score = min(100, 50 + industry_trend * 10)
        score += trend_score * 0.30
        
        # 行业成交额变化 (25%)
        amount_change = industry_data.get('amount_change', 0)
        amount_score = min(100, 50 + amount_change)
        score += amount_score * 0.25
        
        # 行业整体涨幅 (25%)
        industry_pct = industry_data.get('pct_change', 0)
        pct_score = min(100, 50 + industry_pct * 10)
        score += pct_score * 0.25
        
        # 上涨家数占比 (20%)
        up_ratio = industry_data.get('up_ratio', 0.5)
        up_score = up_ratio * 100
        score += up_score * 0.20
        
        return min(100, max(0, score))
    
    def score_holder(self, factors: Dict[str, Any]) -> float:
        """
        筹码评分 (0-100)
        
        因子包括:
        - 股东人数变化率 (40%) - 下降为好
        - 人均持股变化 (30%) - 上升为好
        - 股东集中度 (30%)
        """
        score = 0.0
        
        # 股东人数变化率 (40%) - 下降得高分
        holder_change = factors.get('holder_change_rate', 0)
        if holder_change < -10:
            holder_score = 100
        elif holder_change < 0:
            holder_score = 80 + abs(holder_change) * 2
        elif holder_change < 10:
            holder_score = 50 - holder_change * 3
        else:
            holder_score = max(0, 50 - holder_change * 2)
        score += holder_score * 0.40
        
        # 人均持股变化 (30%) - 上升得高分
        avg_hold_change = factors.get('avg_hold_change', 0)
        if avg_hold_change > 10:
            avg_score = 100
        elif avg_hold_change > 0:
            avg_score = 70 + avg_hold_change * 3
        else:
            avg_score = max(0, 70 + avg_hold_change * 3)
        score += avg_score * 0.30
        
        # 股东集中度 (30%) - >50% 得高分
        concentration = factors.get('concentration_ratio', 0)
        if concentration > 50:
            conc_score = 100
        elif concentration > 30:
            conc_score = 70 + (concentration - 30) * 1.5
        else:
            conc_score = concentration / 30 * 70
        score += conc_score * 0.30
        
        return min(100, max(0, score))
    
    # ==================== 综合评分方法 ====================
    
    def calculate_total_score(self, stock_code: str, stock_name: str,
                              fundamental_factors: Dict[str, Any],
                              trend_factors: Dict[str, Any],
                              valuation_factors: Dict[str, Any],
                              industry_data: Dict[str, Any],
                              holder_factors: Dict[str, Any]) -> ScoreResult:
        """
        计算综合评分
        
        Returns:
            ScoreResult: 评分结果
        """
        # 各维度评分
        fundamental_score = self.score_fundamental(fundamental_factors)
        trend_score = self.score_trend(trend_factors)
        valuation_score = self.score_valuation(valuation_factors)
        industry_score = self.score_industry(industry_data)
        holder_score = self.score_holder(holder_factors)
        
        # 综合评分
        total_score = (
            fundamental_score * self.weights['fundamental'] +
            trend_score * self.weights['trend'] +
            valuation_score * self.weights['valuation'] +
            industry_score * self.weights['industry'] +
            holder_score * self.weights['holder']
        )
        
        # 确定评级
        if total_score >= 90:
            rating = StockRating.STRONG_BUY
        elif total_score >= 80:
            rating = StockRating.BUY
        elif total_score >= 70:
            rating = StockRating.HOLD
        elif total_score >= 60:
            rating = StockRating.REDUCE
        else:
            rating = StockRating.SELL
        
        return ScoreResult(
            stock_code=stock_code,
            stock_name=stock_name,
            total_score=total_score,
            fundamental_score=fundamental_score,
            trend_score=trend_score,
            valuation_score=valuation_score,
            industry_score=industry_score,
            holder_score=holder_score,
            rating=rating
        )
    
    def batch_score(self, stock_data_list: List[Dict[str, Any]]) -> List[ScoreResult]:
        """
        批量评分
        
        Args:
            stock_data_list: 股票数据列表
            
        Returns:
            List[ScoreResult]: 评分结果列表，按总分降序排序
        """
        results = []
        
        for stock_data in stock_data_list:
            try:
                result = self.calculate_total_score(
                    stock_code=stock_data.get('code', ''),
                    stock_name=stock_data.get('name', ''),
                    fundamental_factors=stock_data.get('fundamental_factors', {}),
                    trend_factors=stock_data.get('trend_factors', {}),
                    valuation_factors=stock_data.get('valuation_factors', {}),
                    industry_data=stock_data.get('industry_data', {}),
                    holder_factors=stock_data.get('holder_factors', {})
                )
                results.append(result)
            except Exception as e:
                # 跳过无法评分的股票
                continue
        
        # 按总分降序排序
        results.sort(key=lambda x: x.total_score, reverse=True)
        
        return results


# 单例模式
_scoring_model_instance: Optional[ScoringModel] = None


def get_scoring_model(weights: Optional[Dict[str, float]] = None) -> ScoringModel:
    """获取评分模型单例"""
    global _scoring_model_instance
    if _scoring_model_instance is None:
        _scoring_model_instance = ScoringModel(weights)
    return _scoring_model_instance
