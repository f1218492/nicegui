# A股AI量化选股系统

## 项目目标
每天获取A股行情、财务数据和上市公司公告，使用LLM分析公告的基本面影响和预期差，再结合基本面、技术面因子，使用LightGBM预测未来20/60个交易日相对于沪深300的超额收益，最后生成股票排名。

## 版本历史

### V0.1 - 数据库 + 股票基本信息 + 日线行情
- SQLite数据库设计
- 股票基本信息管理（代码、名称、上市日期、退市日期、ST状态等）
- 日线行情数据获取（开盘价、收盘价、最高价、最低价、成交量、成交额）
- 严格防止未来数据泄露

### V0.2 - 待开发
- 财务数据模块
- 公告下载与解析
- LLM分析模块
- ...

## 目录结构
```
aStockQuant/
├── config/
│   └── settings.py          # 配置文件
├── data/
│   ├── __init__.py
│   ├── database.py          # 数据库连接与管理
│   ├── stock_info.py        # 股票基本信息管理
│   └── market_data.py       # 行情数据获取与存储
├── documents/               # 公告处理（V0.2+）
├── llm/                     # LLM分析（V0.2+）
├── features/                # 特征工程（V0.2+）
├── models/                  # 模型训练（V0.2+）
├── backtest/                # 回测模块（V0.2+）
├── strategy/                # 策略模块（V0.2+）
├── report/                  # 报告生成（V0.2+）
├── tests/
│   ├── __init__.py
│   ├── test_database.py
│   ├── test_stock_info.py
│   └── test_market_data.py
├── requirements.txt
└── README.md
```

## 安装依赖
```bash
pip install -r requirements.txt
```

## 运行方法
```bash
# 初始化数据库
python -m data.database

# 获取股票基本信息
python -m data.stock_info

# 获取日线行情数据
python -m data.market_data
```

## 测试
```bash
python -m pytest tests/
```

## 重要说明
**严禁look-ahead bias**：所有数据必须按照"当时市场真正能够获得的信息"使用。
- 公司公告发布时间为T日20:00，则最早交易时间只能是T+1日
- 不能使用未来财报数据
- 不能使用未来修订数据
- 不能使用未来价格生成特征
