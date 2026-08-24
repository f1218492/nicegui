"""
AI 服务层

统一接口支持多种 AI 模型：
- OpenAI (GPT-4, GPT-3.5)
- Ollama (本地模型)
- DeepSeek
- Qwen (通义千问)
- 其他兼容 OpenAI API 的模型
"""

import json
from typing import Dict, List, Any, Optional, Generator
from dataclasses import dataclass
from enum import Enum
import logging


class AIProvider(Enum):
    """AI 提供商"""
    OPENAI = "openai"
    OLLAMA = "ollama"
    DEEPSEEK = "deepseek"
    QWEN = "qwen"
    CUSTOM = "custom"


@dataclass
class AIConfig:
    """AI 配置"""
    provider: AIProvider
    api_key: str
    api_base: str
    model: str
    temperature: float = 0.2
    max_tokens: int = 2000
    timeout: int = 60


@dataclass
class AIResponse:
    """AI 响应"""
    content: str
    usage: Dict[str, int]
    model: str
    success: bool
    error_message: Optional[str] = None


class AIService:
    """AI 服务类"""
    
    # 默认配置
    DEFAULT_CONFIGS = {
        AIProvider.OPENAI: {
            'api_base': 'https://api.openai.com/v1',
            'model': 'gpt-4',
        },
        AIProvider.OLLAMA: {
            'api_base': 'http://localhost:11434/v1',
            'model': 'llama2',
            'api_key': 'ollama',  # Ollama 不需要真正的 API key
        },
        AIProvider.DEEPSEEK: {
            'api_base': 'https://api.deepseek.com/v1',
            'model': 'deepseek-chat',
        },
        AIProvider.QWEN: {
            'api_base': 'https://dashscope.aliyuncs.com/compatible-mode/v1',
            'model': 'qwen-max',
        },
    }
    
    def __init__(self, config: Optional[AIConfig] = None):
        """
        初始化 AI 服务
        
        Args:
            config: AI 配置，如果为 None 则使用默认配置
        """
        self.config = config
        self._client = None
        self.logger = logging.getLogger(__name__)
    
    def _get_client(self):
        """获取 HTTP 客户端"""
        if self._client is None:
            try:
                import httpx
                self._client = httpx.Client(
                    timeout=self.config.timeout if self.config else 60,
                    headers=self._get_headers()
                )
            except ImportError:
                # 降级使用 requests
                self._client = 'requests'
        return self._client
    
    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        headers = {
            'Content-Type': 'application/json',
        }
        if self.config and self.config.api_key:
            headers['Authorization'] = f'Bearer {self.config.api_key}'
        return headers
    
    def set_config(self, config: AIConfig):
        """更新配置"""
        self.config = config
        self._client = None  # 重置客户端
    
    def test_connection(self) -> bool:
        """测试连接"""
        try:
            response = self.chat("你好", max_tokens=10)
            return response.success
        except Exception as e:
            self.logger.error(f"连接测试失败：{e}")
            return False
    
    def chat(self, 
             prompt: str, 
             system_prompt: Optional[str] = None,
             max_tokens: Optional[int] = None,
             temperature: Optional[float] = None,
             stream: bool = False) -> AIResponse:
        """
        发送聊天请求
        
        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词
            max_tokens: 最大 token 数
            temperature: 温度参数
            stream: 是否流式输出
            
        Returns:
            AIResponse: AI 响应
        """
        if not self.config:
            return AIResponse(
                content="",
                usage={},
                model="",
                success=False,
                error_message="AI 配置未设置"
            )
        
        messages = []
        
        # 添加系统提示
        if system_prompt:
            messages.append({
                'role': 'system',
                'content': system_prompt
            })
        
        # 添加用户提示
        messages.append({
            'role': 'user',
            'content': prompt
        })
        
        # 构建请求体
        payload = {
            'model': self.config.model,
            'messages': messages,
            'temperature': temperature or self.config.temperature,
            'max_tokens': max_tokens or self.config.max_tokens,
            'stream': stream,
        }
        
        try:
            client = self._get_client()
            
            if client == 'requests':
                import requests
                response = requests.post(
                    f"{self.config.api_base}/chat/completions",
                    headers=self._get_headers(),
                    json=payload,
                    timeout=self.config.timeout
                )
                result = response.json()
            else:
                response = client.post(
                    f"{self.config.api_base}/chat/completions",
                    json=payload
                )
                result = response.json()
            
            if 'choices' in result and len(result['choices']) > 0:
                return AIResponse(
                    content=result['choices'][0]['message']['content'],
                    usage=result.get('usage', {}),
                    model=result.get('model', self.config.model),
                    success=True
                )
            elif 'error' in result:
                return AIResponse(
                    content="",
                    usage={},
                    model=self.config.model,
                    success=False,
                    error_message=result['error'].get('message', '未知错误')
                )
            else:
                return AIResponse(
                    content="",
                    usage={},
                    model=self.config.model,
                    success=False,
                    error_message="无效的响应格式"
                )
                
        except Exception as e:
            self.logger.error(f"AI 请求失败：{e}")
            return AIResponse(
                content="",
                usage={},
                model=self.config.model,
                success=False,
                error_message=str(e)
            )
    
    def chat_stream(self,
                    prompt: str,
                    system_prompt: Optional[str] = None,
                    max_tokens: Optional[int] = None,
                    temperature: Optional[float] = None) -> Generator[str, None, None]:
        """
        流式聊天
        
        Yields:
            str: AI 响应的文本片段
        """
        if not self.config:
            yield ""
            return
        
        messages = []
        
        if system_prompt:
            messages.append({
                'role': 'system',
                'content': system_prompt
            })
        
        messages.append({
            'role': 'user',
            'content': prompt
        })
        
        payload = {
            'model': self.config.model,
            'messages': messages,
            'temperature': temperature or self.config.temperature,
            'max_tokens': max_tokens or self.config.max_tokens,
            'stream': True,
        }
        
        try:
            import httpx
            with httpx.stream(
                'POST',
                f"{self.config.api_base}/chat/completions",
                json=payload,
                headers=self._get_headers(),
                timeout=self.config.timeout
            ) as response:
                for line in response.iter_lines():
                    if line.startswith('data: '):
                        data = line[6:]
                        if data.strip() == '[DONE]':
                            break
                        try:
                            result = json.loads(data)
                            if 'choices' in result and len(result['choices']) > 0:
                                delta = result['choices'][0].get('delta', {})
                                content = delta.get('content', '')
                                if content:
                                    yield content
                        except json.JSONDecodeError:
                            continue
                            
        except Exception as e:
            self.logger.error(f"流式请求失败：{e}")
            yield f"[错误：{str(e)}]"
    
    # ==================== 预设分析模板 ====================
    
    def analyze_stock(self, stock_data: Dict[str, Any]) -> AIResponse:
        """
        个股 AI 分析
        
        Args:
            stock_data: 股票数据（包含基本面、技术面、估值等）
            
        Returns:
            AIResponse: AI 分析结果
        """
        system_prompt = """你是一个专业的 A 股分析师。请基于提供的数据进行客观分析，不要编造数据。
输出格式要求：
1. 【数据事实】列出关键财务和行情数据
2. 【量化评分】说明各维度评分
3. 【AI 判断】综合分析
4. 【风险提示】指出主要风险
5. 【结论】给出综合评级"""

        prompt = f"""请分析以下股票数据：

股票代码：{stock_data.get('code', 'N/A')}
股票名称：{stock_data.get('name', 'N/A')}

【基本面数据】
ROE: {stock_data.get('roe', 'N/A')}%
营收增长：{stock_data.get('revenue_growth', 'N/A')}%
净利润增长：{stock_data.get('net_profit_growth', 'N/A')}%
毛利率：{stock_data.get('gross_margin', 'N/A')}%
净利率：{stock_data.get('net_margin', 'N/A')}%
资产负债率：{stock_data.get('debt_ratio', 'N/A')}%

【估值数据】
PE: {stock_data.get('pe', 'N/A')}
PB: {stock_data.get('pb', 'N/A')}
PEG: {stock_data.get('peg', 'N/A')}

【技术面】
当前价格：{stock_data.get('price', 'N/A')}
涨幅：{stock_data.get('price_change', 'N/A')}%
RSI: {stock_data.get('rsi', 'N/A')}

【筹码数据】
股东人数变化：{stock_data.get('holder_change_rate', 'N/A')}%
人均持股：{stock_data.get('avg_hold_per_capita', 'N/A')}

【量化评分】
基本面：{stock_data.get('fundamental_score', 'N/A')}
趋势：{stock_data.get('trend_score', 'N/A')}
估值：{stock_data.get('valuation_score', 'N/A')}
行业：{stock_data.get('industry_score', 'N/A')}
筹码：{stock_data.get('holder_score', 'N/A')}
综合评分：{stock_data.get('total_score', 'N/A')}

请进行专业分析。"""

        return self.chat(prompt, system_prompt=system_prompt)
    
    def analyze_industry(self, industry_data: Dict[str, Any]) -> AIResponse:
        """
        行业 AI 分析
        
        Args:
            industry_data: 行业数据
            
        Returns:
            AIResponse: AI 分析结果
        """
        system_prompt = """你是一个专业的行业分析师。请基于提供的数据进行客观分析。
输出格式要求：
1. 【行业概况】基本信息
2. 【景气度分析】行业趋势判断
3. 【内部分化】龙头与弱势公司
4. 【投资建议】关注方向
5. 【风险提示】"""

        prompt = f"""请分析以下行业数据：

行业名称：{industry_data.get('name', 'N/A')}
行业涨跌幅：{industry_data.get('pct_change', 'N/A')}%
成交额：{industry_data.get('amount', 'N/A')}亿
成交额变化：{industry_data.get('amount_change', 'N/A')}%
上涨家数：{industry_data.get('up_count', 'N/A')}
下跌家数：{industry_data.get('down_count', 'N/A')}
行业平均 PE: {industry_data.get('avg_pe', 'N/A')}
行业平均 PB: {industry_data.get('avg_pb', 'N/A')}

【成分股表现】
龙头股：{', '.join(industry_data.get('leaders', []))}
强势股：{', '.join(industry_data.get('strong_stocks', []))}
弱势股：{', '.join(industry_data.get('weak_stocks', []))}

请进行专业分析。"""

        return self.chat(prompt, system_prompt=system_prompt)
    
    def analyze_financial_report(self, financial_data: Dict[str, Any]) -> AIResponse:
        """
        财报 AI 解读
        
        Args:
            financial_data: 财报数据
            
        Returns:
            AIResponse: AI 分析结果
        """
        system_prompt = """你是一个专业的财报分析师。请基于提供的数据进行客观分析，重点关注盈利质量、成长性和风险点。
输出格式要求：
1. 【盈利质量】★★★★★评级 + 分析
2. 【成长性分析】营收和利润增长
3. 【财务健康】负债和现金流
4. 【需要关注】风险点列表
5. 【总体评价】"""

        prompt = f"""请解读以下财报数据：

报告期：{financial_data.get('report_date', 'N/A')}
营业收入：{financial_data.get('revenue', 'N/A')}亿元
营收同比增长：{financial_data.get('revenue_growth', 'N/A')}%
净利润：{financial_data.get('net_profit', 'N/A')}亿元
净利润同比增长：{financial_data.get('net_profit_growth', 'N/A')}%
ROE: {financial_data.get('roe', 'N/A')}%
毛利率：{financial_data.get('gross_margin', 'N/A')}%
净利率：{financial_data.get('net_margin', 'N/A')}%
资产负债率：{financial_data.get('debt_ratio', 'N/A')}%
经营现金流：{financial_data.get('operating_cashflow', 'N/A')}亿元
应收账款：{financial_data.get('accounts_receivable', 'N/A')}亿元
存货：{financial_data.get('inventory', 'N/A')}亿元

请进行专业财报解读。"""

        return self.chat(prompt, system_prompt=system_prompt)
    
    def explain_selection_result(self, selection_result: List[Dict[str, Any]], 
                                  query: str) -> AIResponse:
        """
        解释选股结果
        
        Args:
            selection_result: 选股结果列表
            query: 原始查询
            
        Returns:
            AIResponse: AI 解释
        """
        system_prompt = """你是一个投资顾问。请解释选股结果，帮助用户理解为什么这些股票被选中。
不要给出具体的买卖建议，而是解释筛选逻辑和风险。"""

        top_stocks = selection_result[:5] if len(selection_result) > 5 else selection_result
        
        stocks_str = "\n".join([
            f"- {s.get('stock_name', 'N/A')} ({s.get('stock_code', 'N/A')}): 综合{s.get('total_score', 0)}分，"
            f"基本面{s.get('fundamental_score', 0)}分，趋势{s.get('trend_score', 0)}分，"
            f"估值{s.get('valuation_score', 0)}分，评级{s.get('rating', 'N/A')}"
            for s in top_stocks
        ])
        
        prompt = f"""用户查询：{query}

选股结果 TOP5：
{stocks_str}

请解释：
1. 这些股票的共同特点
2. 为什么符合用户的筛选条件
3. 需要注意的风险
4. 后续跟踪建议"""

        return self.chat(prompt, system_prompt=system_prompt)


# 单例模式
_ai_service_instance: Optional[AIService] = None


def get_ai_service(config: Optional[AIConfig] = None) -> AIService:
    """获取 AI 服务单例"""
    global _ai_service_instance
    if _ai_service_instance is None:
        _ai_service_instance = AIService(config)
    elif config:
        _ai_service_instance.set_config(config)
    return _ai_service_instance


def create_default_config(provider: AIProvider = AIProvider.OLLAMA) -> AIConfig:
    """创建默认配置"""
    defaults = AIService.DEFAULT_CONFIGS.get(provider, {})
    return AIConfig(
        provider=provider,
        api_key=defaults.get('api_key', ''),
        api_base=defaults.get('api_base', ''),
        model=defaults.get('model', ''),
    )
