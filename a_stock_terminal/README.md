# A 股数据分析终端

基于 PyQt6 + AKShare + Pandas + SQLite 的 A 股数据分析终端。

## 功能特点

- 📊 **实时行情**: 获取沪深京 A 股实时行情数据
- 📈 **K 线图**: 支持日/周/月 K 线，前复权/后复权/不复权
- 🔍 **股票搜索**: 按代码或名称搜索股票
- 🏭 **行业板块**: 行业排行榜及成分股
- 💡 **概念板块**: 概念排行榜及成分股  
- 💰 **财务分析**: 财务指标、三大报表
- 👥 **股东分析**: 股东人数变化、十大股东

## 技术栈

| 模块 | 技术 |
|------|------|
| GUI | PyQt6 |
| 数据源 | AKShare |
| 数据处理 | Pandas |
| 本地数据库 | SQLite |
| ORM | SQLAlchemy |
| K 线图 | PyQtGraph |
| 多线程 | QThread |

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行程序

```bash
cd a_stock_terminal
python main.py
```

## 项目结构

```
a_stock_terminal/
│
├── main.py                 # 程序入口
├── requirements.txt        # 依赖包
│
├── config/
│   └── settings.py        # 配置文件
│
├── ui/
│   └── main_window.py     # 主窗口
│
├── services/
│   ├── market_service.py      # 市场数据服务
│   ├── history_service.py     # 历史行情服务
│   ├── board_service.py       # 板块服务
│   ├── finance_service.py     # 财务服务
│   └── shareholder_service.py # 股东服务
│
├── data/
│   ├── akshare_client.py  # AKShare 客户端
│   └── models.py          # 数据库模型
│
├── workers/
│   ├── market_worker.py   # 市场数据 Worker
│   └── history_worker.py  # 历史数据 Worker
│
├── widgets/
│   ├── stock_table.py     # 股票表格组件
│   └── kline_chart.py     # K 线图组件
│
└── utils/
    ├── logger.py          # 日志工具
    ├── formatter.py       # 格式化工具
    └── constants.py       # 常量定义
```

## 使用说明

### 查看行情
1. 启动程序后自动加载全部 A 股实时行情
2. 点击表头可排序
3. 双击股票查看 K 线图

### 搜索股票
在搜索框输入股票代码或名称，按回车搜索

### 查看 K 线
1. 双击股票进入详情页
2. 切换日/周/月周期
3. 切换前复权/后复权/不复权

## 注意事项

- 首次运行需要安装依赖包
- 需要网络连接获取数据
- 数据来源于 AKShare，请遵守相关使用条款

## 开发计划

- [ ] 行业/概念板块完整功能
- [ ] 财务数据展示
- [ ] 股东人数分析
- [ ] 条件选股器
- [ ] 数据持久化优化
- [ ] 更多技术指标

## License

MIT
