"""
AI 网关 - 统一 AI 服务接口
支持多种模型提供商：OpenAI, DeepSeek, Qwen, Ollama 等
"""
import httpx
import json
from typing import Dict, List, Any, Optional, AsyncGenerator
from datetime import datetime
import logging

from config.settings import settings

logger = logging.getLogger(__name__)


class AIGateway:
    """AI 服务网关"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {
            'provider': settings.ai.provider,
            'api_key': settings.ai.api_key,
            'api_base': settings.ai.api_base,
            'model': settings.ai.model,
            'temperature': settings.ai.temperature,
            'max_tokens': settings.ai.max_tokens,
            'timeout': settings.ai.timeout,
        }
        
        self._client: Optional[httpx.AsyncClient] = None
    
    async def _get_client(self) -> httpx.AsyncClient:
        """获取 HTTP 客户端"""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.config['api_base'],
                headers={
                    'Authorization': f"Bearer {self.config['api_key']}",
                    'Content-Type': 'application/json',
                },
                timeout=httpx.Timeout(self.config['timeout']),
            )
        return self._client
    
    async def close(self):
        """关闭客户端"""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
    
    def _build_prompt(self, analysis_type: str, data: Dict[str, Any]) -> str:
        """构建提示词"""
        prompts = {
            'stock': self._build_stock_prompt(data),
            'finance': self._build_finance_prompt(data),
            'industry': self._build_industry_prompt(data),
            'concept': self._build_concept_prompt(data),
            'screening': self._build_screening_prompt(data),
        }
        return prompts.get(analysis_type, self._build_stock_prompt(data))
    
    def _build_stock_prompt(self, data: Dict[str, Any]) -> str:
        """构建个股分析提示词"""
        return f"""你是一个专业的 A 股分析师。请基于以下数据对股票进行分析：

【数据事实】
股票代码：{data.get('code', '')}
股票名称：{data.get('name', '')}
最新价：{data.get('price', 0)}
涨跌幅：{data.get('pct_chg', 0)}%
PE: {data.get('pe', 0)}
PB: {data.get('pb', 0)}
总市值：{data.get('market_cap', 0)/1e8:.2f}亿

基本面指标：
- ROE: {data.get('roe', 0)}%
- 营收增长率：{data.get('revenue_growth', 0)}%
- 净利润增长率：{data.get('net_profit_growth', 0)}%
- 毛利率：{data.get('gross_margin', 0)}%
- 净利率：{data.get('net_margin', 0)}%

技术面指标：
- 60 日涨跌幅：{data.get('chg_60d', 0)}%
- RSI: {data.get('rsi', 50)}
- 均线排列：{'多头' if data.get('ma_alignment', 0) > 0.5 else '空头'}

筹码指标：
- 股东人数变化：{data.get('holder_change_ratio', 0)}%
- 连续下降期数：{data.get('consecutive_decline', 0)}

综合评分：
- 基本面：{data.get('fundamental_score', 50)}
- 趋势：{data.get('trend_score', 50)}
- 估值：{data.get('valuation_score', 50)}
- 筹码：{data.get('chip_score', 50)}
- 总分：{data.get('total_score', 50)}

请按照以下格式输出分析结果：

一、投资逻辑摘要（50 字内）

二、基本面分析
- 盈利能力评价
- 成长能力评价

三、估值分析
- 当前估值水平判断
- 与行业对比

四、技术趋势分析
- 短期趋势判断
- 关键位置提示

五、筹码分析
- 股东人数变化解读
- 筹码集中度评价

六、主要风险提示
1. ...
2. ...

七、AI 综合评级（强/较强/中等/较弱/弱）

注意：所有分析必须基于上述数据，不要编造任何数字。"""

    def _build_finance_prompt(self, data: Dict[str, Any]) -> str:
        """构建财报分析提示词"""
        return f"""你是一个专业的财务分析师。请分析以下财报数据：

【数据事实】
公司名称：{data.get('name', '')}
报告期：{data.get('report_date', '')}

核心指标：
- 营业收入：{data.get('revenue', 0)/1e8:.2f}亿元，同比增长{data.get('revenue_growth', 0)}%
- 净利润：{data.get('net_profit', 0)/1e8:.2f}亿元，同比增长{data.get('net_profit_growth', 0)}%
- ROE: {data.get('roe', 0)}%
- 毛利率：{data.get('gross_margin', 0)}%
- 净利率：{data.get('net_margin', 0)}%
- 资产负债率：{data.get('debt_ratio', 0)}%
- 经营现金流：{data.get('operating_cashflow', 0)/1e8:.2f}亿元

资产负债表关注：
- 应收账款：{data.get('accounts_receivable', 0)/1e8:.2f}亿元
- 存货：{data.get('inventory', 0)/1e8:.2f}亿元
- 商誉：{data.get('goodwill', 0)/1e8:.2f}亿元

请按照以下格式输出：

一、盈利质量评价（优秀/良好/一般/较差）
理由...

二、成长性分析
- 营收增长评价
- 利润增长评价
- 增长可持续性判断

三、盈利能力分析
- 毛利率变化趋势
- ROE 水平评价

四、财务健康度
- 负债水平评价
- 现金流状况
- 潜在风险点（应收账款/存货/商誉）

五、总体评价（A/B/C/D）

注意：基于数据分析，不要编造数字。"""

    def _build_industry_prompt(self, data: Dict[str, Any]) -> str:
        """构建行业分析提示词"""
        return f"""你是一个行业分析师。请分析以下行业数据：

【数据事实】
行业名称：{data.get('name', '')}
行业涨跌幅：{data.get('pct_chg', 0)}%
成交额：{data.get('amount', 0)/1e8:.2f}亿元
上涨家数：{data.get('rise_count', 0)}
下跌家数：{data.get('fall_count', 0)}
行业 PE: {data.get('industry_pe', 0)}
行业 PB: {data.get('industry_pb', 0)}

请输出：
一、行业景气度判断
二、资金流向分析
三、行业内部分化情况
四、投资建议"""

    def _build_concept_prompt(self, data: Dict[str, Any]) -> str:
        """构建概念分析提示词"""
        return f"""你是一个主题投资分析师。请分析以下概念板块：

【数据事实】
概念名称：{data.get('name', '')}
涨跌幅：{data.get('pct_chg', 0)}%
成交额：{data.get('amount', 0)/1e8:.2f}亿元

请输出：
一、概念热度评价
二、持续性判断
三、龙头股特征
四、风险提示"""

    def _build_screening_prompt(self, data: Dict[str, Any]) -> str:
        """构建选股解释提示词"""
        stocks_info = data.get('stocks', [])[:10]  # 只取前 10 只
        stocks_text = "\n".join([
            f"- {s.get('code', '')} {s.get('name', '')}: 总分{s.get('total_score', 0)}, "
            f"基本面{s.get('fundamental_score', 0)}, 趋势{s.get('trend_score', 0)}, "
            f"估值{s.get('valuation_score', 0)}"
            for s in stocks_info
        ])
        
        return f"""你是一个量化投资顾问。用户通过以下条件筛选出股票：

【筛选条件】
{data.get('conditions', '未指定')}

【筛选结果 TOP10】
{stocks_text}

请输出：
一、筛选逻辑评价
二、结果特征分析
三、共性优势总结
四、需要进一步关注的风险点
五、后续跟踪建议"""

    async def analyze(
        self, 
        analysis_type: str, 
        data: Dict[str, Any],
        stream: bool = False
    ) -> Any:
        """
        执行 AI 分析
        
        Args:
            analysis_type: 分析类型 (stock/finance/industry/concept/screening)
            data: 分析数据
            stream: 是否流式输出
            
        Returns:
            分析结果或生成器
        """
        prompt = self._build_prompt(analysis_type, data)
        
        client = await self._get_client()
        
        payload = {
            'model': self.config['model'],
            'messages': [
                {'role': 'system', 'content': '你是一个专业的 A 股分析师，擅长基于数据进行客观分析。'},
                {'role': 'user', 'content': prompt}
            ],
            'temperature': self.config['temperature'],
            'max_tokens': self.config['max_tokens'],
            'stream': stream,
        }
        
        try:
            if stream:
                return self._stream_response(client, payload)
            
            response = await client.post('/chat/completions', json=payload)
            response.raise_for_status()
            result = response.json()
            
            content = result['choices'][0]['message']['content']
            tokens_used = result.get('usage', {}).get('total_tokens', 0)
            
            # 记录日志
            logger.info(f"AI 分析完成：{analysis_type}, tokens={tokens_used}")
            
            return {
                'content': content,
                'model': self.config['model'],
                'tokens_used': tokens_used,
                'timestamp': datetime.now().isoformat(),
            }
            
        except Exception as e:
            logger.error(f"AI 分析失败：{e}")
            return {
                'content': f'分析失败：{str(e)}',
                'error': True,
            }
    
    async def _stream_response(self, client: httpx.AsyncClient, payload: Dict) -> AsyncGenerator[str, None]:
        """流式响应"""
        async with client.stream('POST', '/chat/completions', json=payload) as response:
            async for line in response.aiter_lines():
                if line.startswith('data: '):
                    data = line[6:]
                    if data.strip() == '[DONE]':
                        break
                    try:
                        chunk = json.loads(data)
                        content = chunk['choices'][0].get('delta', {}).get('content', '')
                        if content:
                            yield content
                    except json.JSONDecodeError:
                        continue
    
    async def parse_query(self, query: str) -> Dict[str, Any]:
        """解析自然语言选股查询"""
        prompt = f"""你是一个选股条件解析器。请将用户的自然语言描述转换为结构化条件。

用户输入：{query}

请提取以下条件（如果有的话）：
- roe_min: ROE 最小值 (%)
- revenue_growth_min: 营收增长率最小值 (%)
- net_profit_growth_min: 净利润增长率最小值 (%)
- pe_max: PE 最大值
- pb_max: PB 最大值
- market_cap_min: 市值最小值 (元)
- market_cap_max: 市值最大值 (元)
- holder_trend: 股东人数趋势 (decreasing/increasing)
- trend_direction: 趋势方向 (upward/downward)
- period_days: 时间周期 (天)

只返回 JSON 格式，不要其他内容。"""

        client = await self._get_client()
        payload = {
            'model': self.config['model'],
            'messages': [
                {'role': 'system', 'content': '你是一个 JSON 格式的数据解析器。'},
                {'role': 'user', 'content': prompt}
            ],
            'temperature': 0.1,
            'max_tokens': 500,
        }
        
        try:
            response = await client.post('/chat/completions', json=payload)
            response.raise_for_status()
            result = response.json()
            content = result['choices'][0]['message']['content']
            
            # 尝试解析 JSON
            try:
                # 清理可能的 markdown 标记
                content = content.replace('```json', '').replace('```', '').strip()
                return json.loads(content)
            except json.JSONDecodeError:
                logger.warning(f"JSON 解析失败，返回空条件：{content}")
                return {}
                
        except Exception as e:
            logger.error(f"解析查询失败：{e}")
            return {}
