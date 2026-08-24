# A 股智能量化分析终端

基于 PyQt6 + AKShare + AI 的 A 股智能量化分析工具

## 功能特点

### 📊 五维评分体系
- **基本面 (30%)**: ROE、营收增长、净利润增长、毛利率、净利率
- **技术趋势 (25%)**: 均线排列、MACD、RSI、成交量
- **估值 (20%)**: PE、PB、市值适中
- **行业景气 (15%)**: 行业强度、板块轮动
- **筹码 (10%)**: 股东人数变化、筹码集中度

### 🤖 AI 智能分析
- 支持多种 AI 模型：OpenAI、DeepSeek、Qwen、Ollama
- 个股深度分析
- 财报解读
- 行业/概念分析
- 自然语言选股

### 📈 数据覆盖
- 沪深京 A 股实时行情
- 历史 K 线数据
- 完整财务指标
- 股东人数及十大股东
- 行业/概念板块

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置 AI（可选）

编辑 `config/settings.yaml`:

```yaml
ai:
  provider: openai  # 或 deepseek, qwen, ollama
  api_key: your_api_key
  api_base: https://api.openai.com/v1
  model: gpt-4o-mini
```

### 运行程序

```bash
python main.py
```

## 项目结构

```
a_stock_terminal/
├── config/           # 配置模块
│   ├── settings.py   # 全局配置
│   └── settings.yaml # YAML 配置文件
├── core/             # 核心引擎
│   ├── ai/          # AI 服务
│   │   └── gateway.py
│   └── quant/       # 量化引擎
│       ├── factor_engine.py  # 因子计算
│       ├── scoring_model.py  # 评分模型
│       └── nlp_parser.py     # NLP 解析
├── data/            # 数据层
│   ├── db/         # 数据库
│   │   ├── models.py
│   │   └── database.py
│   └── akshare_client.py
├── services/        # 业务服务层
├── ui/             # 界面
│   ├── main_window.py
│   └── pages/
├── widgets/        # 自定义控件
├── workers/        # 后台工作线程
├── utils/          # 工具函数
├── logs/           # 日志目录
├── main.py         # 程序入口
└── requirements.txt
```

## 使用示例

### 自然语言选股

在选股页面输入：
```
帮我找出 ROE 大于 15%，净利润增长超过 20%，PE 低于 30，股东人数连续下降的股票
```

系统会自动解析条件并筛选股票。

### 个股 AI 分析

选中股票后点击"AI 分析"，获取：
- 投资逻辑摘要
- 基本面分析
- 估值分析
- 技术趋势
- 筹码分析
- 风险提示
- AI 综合评级

## 评分说明

| 总分 | 评级 | 说明 |
|------|------|------|
| ≥90 | 强 | 各项指标优秀，强烈推荐关注 |
| ≥80 | 较强 | 多数指标良好，建议重点关注 |
| ≥70 | 中等 | 整体表现一般，可适度关注 |
| ≥60 | 较弱 | 存在明显短板，谨慎对待 |
| <60 | 弱 | 多项指标较差，建议回避 |

## 注意事项

1. 本工具仅供学习研究使用，不构成投资建议
2. 股市有风险，投资需谨慎
3. AI 分析基于历史数据，不保证未来表现
4. 请合理使用 AI 调用额度

## 开发计划

- [ ] 完整的 K 线图组件
- [ ] 实时行情推送
- [ ] 更多技术指标
- [ ] 回测功能
- [ ] 自选股管理
- [ ] 预警通知

## License

MIT License
