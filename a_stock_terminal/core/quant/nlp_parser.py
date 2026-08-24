"""
自然语言选股解析器
将用户的中文描述转换为结构化筛选条件
支持："ROE 大于 15%", "净利润增长超过 20%", "股东人数连续下降"等
"""
import re
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)


class NLPParser:
    """自然语言选股条件解析器"""
    
    # 常见关键词映射
    KEYWORD_MAP = {
        # 基本面
        'roe': ['roe', '净资产收益率'],
        'revenue_growth': ['营收增长', '收入增长', '营业收入增长'],
        'net_profit_growth': ['净利润增长', '利润增长', '归母增长'],
        'gross_margin': ['毛利率', '毛利水平'],
        'net_margin': ['净利率', '净利润率'],
        
        # 估值
        'pe': ['pe', '市盈率', '估值'],
        'pb': ['pb', '市净率'],
        'market_cap': ['市值', '总市值'],
        
        # 技术面
        'trend': ['趋势', '均线', '向上', '多头'],
        'volume': ['成交量', '放量', '缩量'],
        
        # 筹码
        'holder_change': ['股东人数', '股东变化', '筹码集中度'],
        
        # 行业/概念
        'industry': ['行业', '所属板块'],
        'concept': ['概念', '题材']
    }
    
    # 比较操作符
    OPERATOR_MAP = {
        '大于': '>',
        '超过': '>',
        '高于': '>',
        '小于': '<',
        '低于': '<',
        '不低于': '>=',
        '不高于': '<=',
        '等于': '=',
        '在...之间': 'between'
    }
    
    def __init__(self):
        pass
    
    def parse_query(self, query: str) -> Dict[str, Any]:
        """
        解析自然语言查询
        
        Args:
            query: 用户输入的中文描述
            
        Returns:
            {
                'conditions': [
                    {'field': 'roe', 'operator': '>', 'value': 15},
                    {'field': 'net_profit_growth', 'operator': '>', 'value': 20},
                    ...
                ],
                'period': '6M',
                'market': 'all',
                'sort_by': 'total_score',
                'sort_order': 'desc'
            }
        """
        result = {
            'conditions': [],
            'period': None,
            'market': 'all',
            'industry': None,
            'concept': None,
            'sort_by': 'total_score',
            'sort_order': 'desc'
        }
        
        # 检测时间周期
        period_match = re.search(r'(最近 | 近)(\d+)(个)?(月 | 季度 | 年|天)', query)
        if period_match:
            num = int(period_match.group(2))
            unit = period_match.group(4)
            if unit == '月':
                result['period'] = f'{num}M'
            elif unit == '季度':
                result['period'] = f'{num}Q'
            elif unit == '年':
                result['period'] = f'{num}Y'
            elif unit == '天':
                result['period'] = f'{num}D'
        
        # 检测市场
        if '沪深' in query or '全部 a 股' in query.lower():
            result['market'] = 'all'
        elif '沪 a' in query.lower() or '上海' in query:
            result['market'] = 'sh'
        elif '深 a' in query.lower() or '深圳' in query:
            result['market'] = 'sz'
        elif '创业板' in query:
            result['market'] = 'cyb'
        elif '科创板' in query:
            result['market'] = 'kcb'
        elif '北交所' in query or '京' in query:
            result['market'] = 'bj'
        
        # 检测行业/概念
        industry_match = re.search(r'(行业 | 所属)(为 | 是 | 属于)?([^\s,，.。]+)', query)
        if industry_match:
            result['industry'] = industry_match.group(3)
        
        concept_match = re.search(r'(概念 | 题材)(为 | 是 | 属于)?([^\s,，.。]+)', query)
        if concept_match:
            result['concept'] = concept_match.group(3)
        
        # 提取数值条件
        conditions = self._extract_numeric_conditions(query)
        result['conditions'].extend(conditions)
        
        # 检测趋势相关条件
        if any(kw in query for kw in ['趋势向上', '均线多头', '股价上涨']):
            result['conditions'].append({
                'field': 'trend_score',
                'operator': '>',
                'value': 60
            })
        
        # 检测股东人数变化
        if '股东人数下降' in query or '股东减少' in query or '筹码集中' in query:
            result['conditions'].append({
                'field': 'holder_change',
                'operator': '<',
                'value': 0
            })
        
        if '股东人数连续下降' in query or '连续减少' in query:
            result['conditions'].append({
                'field': 'holder_consecutive_decrease',
                'operator': '>=',
                'value': 2  # 至少连续 2 期下降
            })
        
        # 检测排序要求
        if '按.*排序' in query or '排序' in query:
            if '涨幅' in query:
                result['sort_by'] = 'change_pct'
            elif '市值' in query:
                result['sort_by'] = 'market_cap'
            elif 'pe' in query.lower() or '市盈率' in query:
                result['sort_by'] = 'pe_ratio'
            elif '评分' in query:
                result['sort_by'] = 'total_score'
        
        return result
    
    def _extract_numeric_conditions(self, query: str) -> List[Dict[str, Any]]:
        """提取数值型条件"""
        conditions = []
        
        # 模式：字段 + 操作符 + 数值
        # 例如："ROE 大于 15%", "PE 低于 30", "净利润增长超过 20%"
        
        patterns = [
            # ROE
            (r'roe\s*(?:的)?(?:值)?\s*([\u4e00-\u9fa5]+)\s*(\d+(?:\.\d+)?)', 'roe'),
            (r'净资产收益率\s*([\u4e00-\u9fa5]+)\s*(\d+(?:\.\d+)?)', 'roe'),
            
            # PE
            (r'pe\s*(?:的)?(?:值)?\s*([\u4e00-\u9fa5]+)\s*(\d+(?:\.\d+)?)', 'pe_ratio'),
            (r'市盈率\s*([\u4e00-\u9fa5]+)\s*(\d+(?:\.\d+)?)', 'pe_ratio'),
            
            # PB
            (r'pb\s*(?:的)?(?:值)?\s*([\u4e00-\u9fa5]+)\s*(\d+(?:\.\d+)?)', 'pb_ratio'),
            (r'市净率\s*([\u4e00-\u9fa5]+)\s*(\d+(?:\.\d+)?)', 'pb_ratio'),
            
            # 营收增长
            (r'(?:营收 | 营业收入 | 收入)\s*(?:增长)?\s*([\u4e00-\u9fa5]+)\s*(\d+(?:\.\d+)?)', 'revenue_growth'),
            
            # 净利润增长
            (r'(?:净利润 | 利润)\s*(?:增长)?\s*([\u4e00-\u9fa5]+)\s*(\d+(?:\.\d+)?)', 'net_profit_growth'),
            
            # 毛利率
            (r'毛利率\s*([\u4e00-\u9fa5]+)\s*(\d+(?:\.\d+)?)', 'gross_margin'),
            
            # 市值
            (r'市值\s*([\u4e00-\u9fa5]+)\s*(\d+(?:\.\d+)?)\s*(亿 | 万)?', 'market_cap'),
        ]
        
        for pattern, field in patterns:
            matches = re.findall(pattern, query, re.IGNORECASE)
            for match in matches:
                if len(match) >= 2:
                    op_text = match[0]
                    value = float(match[1])
                    
                    # 处理单位
                    if len(match) > 2 and match[2]:
                        if match[2] == '亿':
                            value *= 1e8
                        elif match[2] == '万':
                            value *= 1e4
                    
                    # 转换操作符
                    operator = self._parse_operator(op_text)
                    if operator:
                        conditions.append({
                            'field': field,
                            'operator': operator,
                            'value': value
                        })
        
        return conditions
    
    def _parse_operator(self, op_text: str) -> Optional[str]:
        """将中文操作符转换为符号"""
        for cn, symbol in self.OPERATOR_MAP.items():
            if cn in op_text:
                return symbol
        return '>'  # 默认大于
    
    def validate_conditions(self, conditions: List[Dict]) -> bool:
        """验证条件的合法性"""
        valid_fields = {
            'roe', 'revenue_growth', 'net_profit_growth', 'gross_margin', 
            'net_margin', 'pe_ratio', 'pb_ratio', 'market_cap',
            'trend_score', 'holder_change', 'total_score'
        }
        valid_operators = {'>', '<', '>=', '<=', '=', 'between'}
        
        for cond in conditions:
            if cond.get('field') not in valid_fields:
                logger.warning(f"无效字段：{cond.get('field')}")
                return False
            if cond.get('operator') not in valid_operators:
                logger.warning(f"无效操作符：{cond.get('operator')}")
                return False
        
        return True


# 全局单例
nlp_parser = NLPParser()
