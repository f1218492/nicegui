"""
自然语言解析器
将用户的自然语言选股条件转换为结构化查询条件
"""
import re
from typing import Dict, List, Any, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class NLPParser:
    """自然语言选股条件解析器"""
    
    def __init__(self):
        # 定义关键词映射
        self.factor_keywords = {
            'roe': ['roe', '净资产收益率'],
            'revenue_growth': ['营收增长', '收入增长', '营业收入增长'],
            'net_profit_growth': ['净利润增长', '利润增长', '归母净利增长'],
            'pe': ['pe', '市盈率', '估值'],
            'pb': ['pb', '市净率'],
            'market_cap': ['市值', '总市值'],
            'turnover': ['换手率', '成交活跃度'],
            'dividend_yield': ['股息率', '分红'],
            'gross_margin': ['毛利率'],
            'debt_ratio': ['负债率', '资产负债率'],
        }
        
        self.trend_keywords = {
            'upward': ['向上', '上涨', '上升', '趋势向上', '走强'],
            'downward': ['向下', '下跌', '下降', '趋势向下', '走弱'],
            'breakthrough': ['突破', '创新高', '强势'],
        }
        
        self.chip_keywords = {
            'holder_decrease': ['股东人数下降', '股东减少', '筹码集中', '股东人数持续下降'],
            'holder_increase': ['股东人数增加', '股东增多', '筹码分散'],
        }
    
    def parse(self, query: str) -> Dict[str, Any]:
        """
        解析自然语言查询
        
        Args:
            query: 用户输入的自然语言
            
        Returns:
            结构化条件字典
        """
        conditions = {
            'original_query': query,
            'fundamental': {},
            'trend': {},
            'chip': {},
            'industry': None,
            'concept': None,
            'market': None,
        }
        
        query_lower = query.lower()
        
        # 解析 ROE 条件
        roe_match = self._extract_numeric_condition(query, 'roe')
        if roe_match:
            conditions['fundamental']['roe_min'] = roe_match[0]
        
        # 解析营收增长
        rev_match = self._extract_numeric_condition(query, '营收')
        if rev_match:
            conditions['fundamental']['revenue_growth_min'] = rev_match[0]
        
        # 解析净利润增长
        net_match = self._extract_numeric_condition(query, '净利润')
        if net_match:
            conditions['fundamental']['net_profit_growth_min'] = net_match[0]
        
        # 解析 PE 条件
        pe_match = self._extract_numeric_condition(query, 'pe')
        if not pe_match:
            pe_match = self._extract_numeric_condition(query, '市盈率')
        if pe_match:
            conditions['fundamental']['pe_max'] = pe_match[1] if pe_match[1] else pe_match[0]
            conditions['fundamental']['pe_min'] = pe_match[0] if pe_match[0] < pe_match[1] else 0
        
        # 解析市值条件
        cap_match = self._extract_numeric_condition(query, '市值')
        if cap_match:
            conditions['fundamental']['market_cap_min'] = cap_match[0] * 1e8
            conditions['fundamental']['market_cap_max'] = cap_match[1] * 1e8 if cap_match[1] else cap_match[0] * 10
        
        # 解析趋势条件
        for key, keywords in self.trend_keywords.items():
            for kw in keywords:
                if kw in query_lower or kw in query:
                    conditions['trend']['direction'] = key
                    break
        
        # 解析时间周期
        period_match = re.search(r'(\d+)[个]? (月|天|日|周|年)|最近 (\d+)[个]? (月|天|日|周|年)', query)
        if period_match:
            num = int(period_match.group(1) or period_match.group(3))
            unit = period_match.group(2) or period_match.group(4)
            days = self._convert_to_days(num, unit)
            conditions['trend']['period_days'] = days
        
        # 解析股东人数条件
        for key, keywords in self.chip_keywords.items():
            for kw in keywords:
                if kw in query:
                    conditions['chip']['holder_trend'] = 'decreasing' if 'decrease' in key else 'increasing'
                    break
        
        # 解析行业
        industry_match = re.search(r'行业 [是：为]*(\w+)', query)
        if industry_match:
            conditions['industry'] = industry_match.group(1)
        
        # 解析概念
        concept_match = re.search(r'概念 [是：为]*(\w+)', query)
        if concept_match:
            conditions['concept'] = concept_match.group(1)
        
        # 解析市场
        if '沪市' in query or '上海' in query or '主板' in query:
            conditions['market'] = 'sh'
        elif '深市' in query or '深圳' in query:
            conditions['market'] = 'sz'
        elif '创业板' in query:
            conditions['market'] = 'cyb'
        elif '科创板' in query:
            conditions['market'] = 'kcb'
        elif '北交所' in query:
            conditions['market'] = 'bj'
        
        logger.info(f"NLP 解析完成：{query} -> {conditions}")
        return conditions
    
    def _extract_numeric_condition(self, text: str, keyword: str) -> Optional[Tuple[float, Optional[float]]]:
        """
        提取数值条件
        
        Returns:
            (min_value, max_value) 或 None
        """
        # 查找包含关键词的句子
        patterns = [
            rf'{keyword}[\s]*[大于 | 超过 | >][\s]*(\d+(?:\.\d+)?)',
            rf'{keyword}[\s]*[小于 | <][\s]*(\d+(?:\.\d+)?)',
            rf'{keyword}[\s]*[在][\s]*(\d+(?:\.\d+)?)\s*[-~至到]\s*(\d+(?:\.\d+)?)',
            rf'(\d+(?:\.\d+)?)\s*[%]?[\s]*[大于 | 超过][\s]*{keyword}',
            rf'{keyword}[\s]*(\d+(?:\.\d+)?)\s*[-~至到]\s*(\d+(?:\.\d+)?)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                groups = match.groups()
                if len(groups) == 2 and groups[1]:
                    return (float(groups[0]), float(groups[1]))
                elif len(groups) >= 1:
                    return (float(groups[0]), None)
        
        return None
    
    def _convert_to_days(self, num: int, unit: str) -> int:
        """将时间单位转换为天数"""
        unit_map = {
            '天': 1,
            '日': 1,
            '周': 7,
            '月': 30,
            '年': 365,
        }
        return num * unit_map.get(unit, 1)
    
    def to_filter_function(self, conditions: Dict[str, Any]):
        """
        将条件转换为筛选函数
        
        Returns:
            可用于 pandas DataFrame 筛选的函数字符串
        """
        filters = []
        
        # 基本面条件
        fundamental = conditions.get('fundamental', {})
        
        if 'roe_min' in fundamental:
            filters.append(f"roe >= {fundamental['roe_min']}")
        
        if 'revenue_growth_min' in fundamental:
            filters.append(f"revenue_growth >= {fundamental['revenue_growth_min']}")
        
        if 'net_profit_growth_min' in fundamental:
            filters.append(f"net_profit_growth >= {fundamental['net_profit_growth_min']}")
        
        if 'pe_max' in fundamental:
            filters.append(f"pe <= {fundamental['pe_max']}")
        
        if 'pe_min' in fundamental:
            filters.append(f"pe >= {fundamental['pe_min']}")
        
        if 'market_cap_min' in fundamental:
            filters.append(f"market_cap >= {fundamental['market_cap_min']}")
        
        # 返回筛选条件字符串
        return ' & '.join(filters) if filters else None


# 测试
if __name__ == '__main__':
    parser = NLPParser()
    
    test_queries = [
        "帮我找出 ROE 大于 15% 的股票",
        "净利润增长超过 20%，PE 低于 30",
        "最近半年趋势向上，股东人数持续下降",
        "营收增长大于 10%，市值在 50 亿到 500 亿之间",
        "ROE 大于 15%，净利润增长超过 20%，估值低于行业平均，股东人数连续下降",
    ]
    
    for q in test_queries:
        result = parser.parse(q)
        print(f"\n查询：{q}")
        print(f"结果：{result}")
