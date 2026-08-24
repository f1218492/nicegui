"""
自然语言选股解析器

将用户的自然语言描述转换为量化筛选条件：
- "找出 ROE 大于 15% 的股票" -> {'roe': {'min': 15}}
- "净利润增长超过 20%" -> {'net_profit_growth': {'min': 20}}
- "股东人数下降" -> {'holder_change_rate': {'max': 0}}
"""

import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass


@dataclass
class FilterCondition:
    """筛选条件"""
    field: str           # 字段名
    operator: str        # 操作符：min, max, equals, contains
    value: Any           # 值
    description: str     # 条件描述


class NLPParser:
    """自然语言解析器"""
    
    # 字段映射表
    FIELD_MAPPING = {
        # 基本面
        'roe': ['roe', '净资产收益率'],
        'revenue_growth': ['营收增长', '营业收入增长', '收入增长'],
        'net_profit_growth': ['净利润增长', '利润增长', '净利增长'],
        'gross_margin': ['毛利率', '毛利水平'],
        'net_margin': ['净利率', '净利润率'],
        'debt_ratio': ['负债率', '资产负债率', '杠杆率'],
        
        # 估值
        'pe': ['pe', '市盈率', '估值'],
        'pb': ['pb', '市净率'],
        'peg': ['peg', 'peg 指标'],
        'market_cap': ['市值', '总市值', '规模'],
        
        # 趋势
        'price_change': ['涨幅', '涨跌幅', '股价变化'],
        'volume_change': ['成交量变化', '放量', '缩量'],
        'ma5': ['ma5', '5 日均线'],
        'ma20': ['ma20', '20 日均线'],
        'ma60': ['ma60', '60 日均线'],
        
        # 筹码
        'holder_change_rate': ['股东人数变化', '股东户数变化', '股东变化'],
        'avg_hold_per_capita': ['人均持股', '户均持股'],
        'concentration_ratio': ['股东集中度', '持股比例'],
        
        # 行业/概念
        'industry': ['行业', '所属行业'],
        'concept': ['概念', '所属概念'],
        
        # 其他
        'price': ['股价', '价格', '最新价'],
        'turnover_rate': ['换手率', '换手'],
    }
    
    # 比较词映射
    COMPARISON_WORDS = {
        '大于': 'min',
        '超过': 'min',
        '高于': 'min',
        '以上': 'min',
        '不小于': 'min',
        '至少': 'min',
        
        '小于': 'max',
        '低于': 'max',
        '以下': 'max',
        '不大于': 'max',
        '至多': 'max',
        
        '等于': 'equals',
        '是': 'equals',
        '为': 'equals',
        
        '包含': 'contains',
        '属于': 'contains',
    }
    
    # 趋势词
    TREND_UP = ['上涨', '上升', '向上', '走强', '突破', '多头']
    TREND_DOWN = ['下跌', '下降', '向下', '走弱', '破位', '空头']
    
    def __init__(self):
        pass
    
    def parse(self, query: str) -> Dict[str, Any]:
        """
        解析自然语言查询
        
        Args:
            query: 用户输入的自然语言
            
        Returns:
            Dict: 解析后的筛选条件和配置
        """
        result = {
            'filters': [],           # 筛选条件列表
            'market': 'all',         # 市场
            'sort_by': None,         # 排序字段
            'sort_order': 'desc',    # 排序方向
            'top_n': None,           # 取前 N 只
            'raw_query': query       # 原始查询
        }
        
        # 提取市场
        market_match = re.search(r'(沪深京 | 沪深 | 深市 | 沪市 | 主板 | 创业板 | 科创板 | 北交所)', query)
        if market_match:
            result['market'] = market_match.group(1)
        
        # 提取 Top N
        top_match = re.search(r'前 (\d+) 只|top\s*(\d+)|(\d+) 强', query, re.IGNORECASE)
        if top_match:
            n = int(top_match.group(1) or top_match.group(2) or top_match.group(3))
            result['top_n'] = n
        
        # 提取排序
        sort_match = re.search(r'按 (涨幅 | 跌幅 | 评分 |pe|pb|市值 | 换手率) 排序', query)
        if sort_match:
            sort_field = sort_match.group(1)
            result['sort_by'] = self._normalize_sort_field(sort_field)
            
            if '降序' in query or '从高到低' in query:
                result['sort_order'] = 'desc'
            elif '升序' in query or '从低到高' in query:
                result['sort_order'] = 'asc'
            elif sort_field in ['跌幅', 'pe', 'pb']:
                result['sort_order'] = 'asc'
        
        # 提取筛选条件
        filters = self._extract_filters(query)
        result['filters'] = filters
        
        return result
    
    def _normalize_sort_field(self, field: str) -> str:
        """标准化排序字段"""
        mapping = {
            '涨幅': 'price_change',
            '跌幅': 'price_change',
            '评分': 'total_score',
            'pe': 'pe',
            'pb': 'pb',
            '市值': 'market_cap',
            '换手率': 'turnover_rate'
        }
        return mapping.get(field, field)
    
    def _extract_filters(self, query: str) -> List[FilterCondition]:
        """提取筛选条件"""
        filters = []
        
        # 模式 1: 字段 + 比较词 + 数值
        # 例如："ROE 大于 15%", "PE 小于 30"
        pattern1 = r'([\u4e00-\u9fa5a-zA-Z]+)\s*(大于 | 超过 | 高于 | 以上 | 小于 | 低于 | 以下 | 等于 | 是 | 为)\s*(\d+(?:\.\d+)?)\s*%?'
        matches1 = re.findall(pattern1, query)
        
        for match in matches1:
            field_name = match[0]
            comparison = match[1]
            value = float(match[2])
            
            field = self._find_field(field_name)
            if field:
                operator = self.COMPARISON_WORDS.get(comparison, 'min')
                
                # 处理百分比
                if '%' in match[0] or field in ['roe', 'revenue_growth', 'net_profit_growth', 
                                                  'gross_margin', 'net_margin', 'debt_ratio']:
                    pass  # 已经是百分比值
                elif field == 'pe' and value > 100:
                    value = value / 100  # 可能是输入了百分比格式
                
                filters.append(FilterCondition(
                    field=field,
                    operator=operator,
                    value=value,
                    description=f"{field_name} {comparison} {value}"
                ))
        
        # 模式 2: 范围
        # 例如："PE 在 10 到 30 之间", "市值 50 亿到 500 亿"
        pattern2 = r'([\u4e00-\u9fa5a-zA-Z]+)\s*在\s*(\d+(?:\.\d+)?)\s*(亿 | 万)?\s*到\s*(\d+(?:\.\d+)?)\s*(亿 | 万)?'
        matches2 = re.findall(pattern2, query)
        
        for match in matches2:
            field_name = match[0]
            min_val = float(match[1])
            min_unit = match[2]
            max_val = float(match[3])
            max_unit = match[4]
            
            # 单位转换
            if min_unit == '亿':
                min_val *= 100000000
            elif min_unit == '万':
                min_val *= 10000
            
            if max_unit == '亿':
                max_val *= 100000000
            elif max_unit == '万':
                max_val *= 10000
            
            field = self._find_field(field_name)
            if field:
                filters.append(FilterCondition(
                    field=field,
                    operator='min',
                    value=min_val,
                    description=f"{field_name} >= {min_val}"
                ))
                filters.append(FilterCondition(
                    field=field,
                    operator='max',
                    value=max_val,
                    description=f"{field_name} <= {max_val}"
                ))
        
        # 模式 3: 趋势词
        # 例如："股价趋势向上", "股东人数下降"
        for field_name, aliases in self.FIELD_MAPPING.items():
            for alias in aliases:
                if alias in query:
                    # 检查是否有趋势词
                    for trend_word in self.TREND_UP:
                        if trend_word in query and f"{alias}{trend_word}" in query or f"{trend_word}{alias}" in query:
                            if field_name in ['holder_change_rate']:
                                # 股东人数上升是负面信号
                                filters.append(FilterCondition(
                                    field=field_name,
                                    operator='max',
                                    value=0,
                                    description=f"{alias} 上升（负面）"
                                ))
                            else:
                                filters.append(FilterCondition(
                                    field=field_name,
                                    operator='min',
                                    value=0,
                                    description=f"{alias} 向上"
                                ))
                    
                    for trend_word in self.TREND_DOWN:
                        if trend_word in query and f"{alias}{trend_word}" in query or f"{trend_word}{alias}" in query:
                            if field_name in ['holder_change_rate']:
                                # 股东人数下降是正面信号
                                filters.append(FilterCondition(
                                    field=field_name,
                                    operator='max',
                                    value=-5,
                                    description=f"{alias} 下降（正面）"
                                ))
                            else:
                                filters.append(FilterCondition(
                                    field=field_name,
                                    operator='max',
                                    value=0,
                                    description=f"{alias} 向下"
                                ))
        
        # 模式 4: 特定短语
        # "股东人数持续下降"
        if '股东人数' in query and ('下降' in query or '减少' in query):
            has_continuous = '持续' in query or '连续' in query
            threshold = -10 if has_continuous else -5
            filters.append(FilterCondition(
                field='holder_change_rate',
                operator='max',
                value=threshold,
                description=f"股东人数{'持续' if has_continuous else ''}下降"
            ))
        
        # "低估值"
        if '低估值' in query or '低估' in query:
            filters.append(FilterCondition(
                field='pe',
                operator='max',
                value=30,
                description="低估值 (PE<30)"
            ))
            filters.append(FilterCondition(
                field='pb',
                operator='max',
                value=5,
                description="低估值 (PB<5)"
            ))
        
        # "高成长"
        if '高成长' in query or '成长型' in query:
            filters.append(FilterCondition(
                field='net_profit_growth',
                operator='min',
                value=20,
                description="高成长 (净利润增长>20%)"
            ))
        
        # "价值型"
        if '价值型' in query or '价值投资' in query:
            filters.append(FilterCondition(
                field='roe',
                operator='min',
                value=15,
                description="价值型 (ROE>15%)"
            ))
            filters.append(FilterCondition(
                field='pe',
                operator='max',
                value=25,
                description="价值型 (PE<25)"
            ))
        
        # "趋势型"
        if '趋势型' in query or '趋势向上' in query:
            filters.append(FilterCondition(
                field='price_change',
                operator='min',
                value=0,
                description="趋势向上"
            ))
        
        return filters
    
    def _find_field(self, field_name: str) -> Optional[str]:
        """根据别名查找标准字段名"""
        field_name_lower = field_name.lower().strip()
        
        # 直接匹配
        if field_name_lower in self.FIELD_MAPPING:
            return field_name_lower
        
        # 别名匹配
        for field, aliases in self.FIELD_MAPPING.items():
            for alias in aliases:
                if alias in field_name_lower or field_name_lower in alias:
                    return field
        
        # 模糊匹配
        for field, aliases in self.FIELD_MAPPING.items():
            for alias in aliases:
                if alias in field_name_lower:
                    return field
        
        return None
    
    def to_pandas_query(self, parsed_result: Dict[str, Any]) -> str:
        """
        将解析结果转换为 Pandas 查询语句
        
        Args:
            parsed_result: parse() 方法的返回值
            
        Returns:
            str: Pandas query 语句
        """
        conditions = []
        
        for condition in parsed_result.get('filters', []):
            field = condition.field
            op = condition.operator
            value = condition.value
            
            if op == 'min':
                conditions.append(f"`{field}` >= {value}")
            elif op == 'max':
                conditions.append(f"`{field}` <= {value}")
            elif op == 'equals':
                conditions.append(f"`{field}` == {value}")
            elif op == 'contains':
                conditions.append(f"`{field}`.str.contains('{value}')")
        
        if not conditions:
            return ""
        
        return " and ".join(conditions)
    
    def to_dict_conditions(self, parsed_result: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """
        将解析结果转换为字典形式的条件
        
        Args:
            parsed_result: parse() 方法的返回值
            
        Returns:
            Dict: {field: {operator: value}}
        """
        conditions = {}
        
        for condition in parsed_result.get('filters', []):
            field = condition.field
            op = condition.operator
            value = condition.value
            
            if field not in conditions:
                conditions[field] = {}
            
            conditions[field][op] = value
        
        return conditions


# 单例模式
_parser_instance: Optional[NLPParser] = None


def get_nlp_parser() -> NLPParser:
    """获取 NLP 解析器单例"""
    global _parser_instance
    if _parser_instance is None:
        _parser_instance = NLPParser()
    return _parser_instance


# 测试示例
if __name__ == "__main__":
    parser = get_nlp_parser()
    
    test_queries = [
        "找出 ROE 大于 15%，净利润增长超过 20% 的股票",
        "PE 小于 30，股东人数下降的前 20 只股票",
        "帮我找低估值高成长的股票",
        "沪深 A 股中 ROE 在 10 到 20 之间的价值型股票",
        "股东人数持续下降，趋势向上的股票"
    ]
    
    for query in test_queries:
        print(f"\n查询：{query}")
        result = parser.parse(query)
        print(f"解析结果：{result}")
        print(f"Pandas Query: {parser.to_pandas_query(result)}")
        print(f"Dict Conditions: {parser.to_dict_conditions(result)}")
