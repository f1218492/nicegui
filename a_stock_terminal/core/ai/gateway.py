"""
AI 服务网关 - 统一多模型接口
支持：OpenAI, DeepSeek, Qwen, Ollama 等
安全设计：数据事实与 AI 判断分离，防止幻觉
"""
import httpx
import json
from typing import Dict, Any, Optional, List, AsyncGenerator
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class AIGateway:
    """AI 服务网关"""
    
    # 预设分析模板
    PROMPT_TEMPLATES = {
        'stock_analysis': """你是一个专业的 A 股分析师。请基于以下数据进行客观分析，不要编造任何数字。

【数据事实】
股票代码：{code}
股票名称：{name}
最新价：{price}
涨跌幅：{change_pct}%
PE: {pe}
PB: {pb}
总市值：{market_cap}
ROE: {roe}%
营收增长率：{revenue_growth}%
净利润增长率：{net_profit_growth}%
毛利率：{gross_margin}%
趋势评分：{trend_score}
估值评分：{value_score}
筹码评分：{holder_score}

请按以下结构输出分析（800 字以内）：
一、投资逻辑概述
二、基本面分析（盈利能力、成长性）
三、估值水平
四、技术趋势
五、主要风险
六、AI 综合评分（0-100）及理由

注意：所有分析必须基于上述数据，不要编造数字。""",

        'finance_analysis': """你是一个专业的财报分析师。请基于以下财务数据进行客观分析。

【数据事实】
股票代码：{code}
报告期：{report_date}
营业收入：{revenue}亿，同比增长{revenue_growth}%
净利润：{net_profit}亿，同比增长{net_profit_growth}%
ROE: {roe}%
毛利率：{gross_margin}%
净利率：{net_margin}%
资产负债率：{debt_ratio}%
经营现金流：{operating_cashflow}亿

请按以下结构输出分析（600 字以内）：
一、盈利质量评价
二、成长性分析
三、财务健康度
四、需要关注的风险点
五、财报质量评级（A/B/C/D）

注意：只分析给定数据，不推测未提供的信息。""",

        'industry_analysis': """你是一个行业研究专家。请基于以下数据进行行业分析。

【数据事实】
行业名称：{industry_name}
行业涨跌幅：{change_pct}%
成交额：{amount}亿
上涨家数：{rise_count}
下跌家数：{fall_count}
行业平均 PE: {pe_avg}
行业强度评分：{score}

请按以下结构输出分析（500 字以内）：
一、行业景气度判断
二、行业趋势分析
三、内部强弱分化
四、投资建议
五、行业评分（0-100）""",

        'screening_explanation': """你是一个量化投资顾问。请解释以下选股结果的合理性。

【筛选条件】
{conditions}

【入选股票】
{stocks}

请分析：
一、筛选逻辑的合理性
二、入选股票的共同特征
三、潜在风险提示
四、后续跟踪建议

注意：基于给定数据分析，不添加主观臆断。"""
    }
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.api_key = self.config.get('api_key', '')
        self.base_url = self.config.get('base_url', 'https://api.openai.com/v1')
        self.model = self.config.get('model', 'gpt-3.5-turbo')
        self.temperature = self.config.get('temperature', 0.2)
        self.timeout = self.config.get('timeout', 60)
        self.provider = self.config.get('provider', 'openai')
    
    def update_config(self, config: Dict[str, Any]):
        """更新配置"""
        self.config.update(config)
        if 'api_key' in config:
            self.api_key = config['api_key']
        if 'base_url' in config:
            self.base_url = config['base_url']
        if 'model' in config:
            self.model = config['model']
        if 'temperature' in config:
            self.temperature = config['temperature']
        if 'provider' in config:
            self.provider = config['provider']
    
    def _build_headers(self) -> Dict[str, str]:
        """构建请求头"""
        return {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
    
    def _build_payload(self, prompt: str, stream: bool = False) -> Dict[str, Any]:
        """构建请求体"""
        return {
            'model': self.model,
            'messages': [
                {'role': 'system', 'content': '你是一个专业的 A 股量化分析助手，基于数据进行客观分析，不编造数字。'},
                {'role': 'user', 'content': prompt}
            ],
            'temperature': self.temperature,
            'stream': stream,
            'max_tokens': 1500
        }
    
    async def analyze_stock(self, stock_data: Dict[str, Any]) -> Optional[str]:
        """个股 AI 分析"""
        prompt = self.PROMPT_TEMPLATES['stock_analysis'].format(
            code=stock_data.get('code', ''),
            name=stock_data.get('name', ''),
            price=stock_data.get('price', 0),
            change_pct=stock_data.get('change_pct', 0),
            pe=stock_data.get('pe_ratio', 0),
            pb=stock_data.get('pb_ratio', 0),
            market_cap=stock_data.get('total_mv', 0),
            roe=stock_data.get('roe', 0),
            revenue_growth=stock_data.get('revenue_growth', 0),
            net_profit_growth=stock_data.get('net_profit_growth', 0),
            gross_margin=stock_data.get('gross_margin', 0),
            trend_score=stock_data.get('trend_score', 50),
            value_score=stock_data.get('value_score', 50),
            holder_score=stock_data.get('holder_score', 50)
        )
        
        return await self._call_ai(prompt)
    
    async def analyze_finance(self, finance_data: Dict[str, Any]) -> Optional[str]:
        """财报 AI 分析"""
        prompt = self.PROMPT_TEMPLATES['finance_analysis'].format(
            code=finance_data.get('code', ''),
            report_date=finance_data.get('report_date', ''),
            revenue=finance_data.get('revenue', 0),
            revenue_growth=finance_data.get('revenue_growth', 0),
            net_profit=finance_data.get('net_profit', 0),
            net_profit_growth=finance_data.get('net_profit_growth', 0),
            roe=finance_data.get('roe', 0),
            gross_margin=finance_data.get('gross_margin', 0),
            net_margin=finance_data.get('net_margin', 0),
            debt_ratio=finance_data.get('debt_ratio', 0),
            operating_cashflow=finance_data.get('operating_cashflow', 0)
        )
        
        return await self._call_ai(prompt)
    
    async def analyze_industry(self, industry_data: Dict[str, Any]) -> Optional[str]:
        """行业 AI 分析"""
        prompt = self.PROMPT_TEMPLATES['industry_analysis'].format(
            industry_name=industry_data.get('name', ''),
            change_pct=industry_data.get('change_pct', 0),
            amount=industry_data.get('amount', 0),
            rise_count=industry_data.get('rise_count', 0),
            fall_count=industry_data.get('fall_count', 0),
            pe_avg=industry_data.get('pe_avg', 0),
            score=industry_data.get('score', 50)
        )
        
        return await self._call_ai(prompt)
    
    async def explain_screening(self, conditions: str, stocks: List[Dict]) -> Optional[str]:
        """选股结果解释"""
        stocks_text = '\n'.join([f"- {s.get('code')} {s.get('name')}: 综合评分{s.get('total_score', 0)}" for s in stocks[:10]])
        
        prompt = self.PROMPT_TEMPLATES['screening_explanation'].format(
            conditions=conditions,
            stocks=stocks_text
        )
        
        return await self._call_ai(prompt)
    
    async def _call_ai(self, prompt: str, stream: bool = False) -> Optional[str]:
        """调用 AI 接口"""
        if not self.api_key:
            logger.warning("AI API Key 未配置")
            return "AI 服务未配置，请在设置中配置 API Key"
        
        payload = self._build_payload(prompt, stream)
        headers = self._build_headers()
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload
                )
                
                if response.status_code == 200:
                    data = response.json()
                    content = data['choices'][0]['message']['content']
                    return content
                else:
                    logger.error(f"AI 请求失败：{response.status_code} - {response.text}")
                    return f"AI 服务调用失败：{response.status_code}"
                    
        except Exception as e:
            logger.error(f"AI 调用异常：{e}")
            return f"AI 服务异常：{str(e)}"
    
    async def stream_chat(self, prompt: str) -> AsyncGenerator[str, None]:
        """流式对话"""
        if not self.api_key:
            yield "AI 服务未配置"
            return
        
        payload = self._build_payload(prompt, stream=True)
        headers = self._build_headers()
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                async with client.stream(
                    'POST',
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload
                ) as response:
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
                            except:
                                continue
        except Exception as e:
            logger.error(f"流式对话异常：{e}")
            yield f"错误：{str(e)}"
    
    def test_connection(self) -> bool:
        """测试连接（同步方法用于配置界面）"""
        import requests
        if not self.api_key:
            return False
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self._build_headers(),
                json={
                    'model': self.model,
                    'messages': [{'role': 'user', 'content': 'Hello'}],
                    'max_tokens': 10
                },
                timeout=10
            )
            return response.status_code == 200
        except:
            return False


# 工厂函数
def create_ai_gateway(config: Dict[str, Any] = None) -> AIGateway:
    """创建 AI 网关实例"""
    return AIGateway(config)
