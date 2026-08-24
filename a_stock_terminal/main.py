"""
A 股智能量化分析终端 - 主程序入口
PyQt6 + AKShare + Pandas + SQLite + AI
"""
import sys
import asyncio
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView, QHBoxLayout, QLineEdit, QMessageBox
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QObject
from PyQt6.QtGui import QFont
import pyqtgraph as pg

# 导入配置
from config.settings import settings

# 导入数据层
from data.db.models import create_session_factory, StockBasic, StockQuote
from data.akshare_client import ak_client

# 导入核心引擎
from core.quant.factor_engine import factor_engine
from core.quant.scoring_model import scoring_model
from core.quant.nlp_parser import nlp_parser
from core.ai.gateway import AIGateway

# 初始化数据库
SessionLocal = create_session_factory(f"sqlite:///{settings.db_path}")


class DataWorker(QObject):
    """数据获取工作线程"""
    data_ready = pyqtSignal(object)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, fetch_func, *args, **kwargs):
        super().__init__()
        self.fetch_func = fetch_func
        self.args = args
        self.kwargs = kwargs
    
    def run(self):
        try:
            result = self.fetch_func(*self.args, **self.kwargs)
            self.data_ready.emit(result)
        except Exception as e:
            self.error_occurred.emit(str(e))


class MainWindow(QMainWindow):
    """主窗口"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("A 股智能量化分析终端")
        self.setGeometry(100, 100, 1400, 900)
        
        # 初始化 AI 网关
        ai_config = {
            'provider': settings.ai_provider,
            'api_key': settings.ai_api_key,
            'base_url': settings.ai_base_url,
            'model': settings.ai_model,
            'temperature': 0.2
        }
        self.ai_gateway = AIGateway(ai_config)
        
        # 创建工作线程
        self.worker_thread = QThread()
        self.worker = None
        
        # 创建主界面
        self.init_ui()
        
        # 加载初始数据
        self.load_market_data()
    
    def init_ui(self):
        """初始化 UI"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # 标题栏
        title_label = QLabel("A 股智能量化分析终端")
        title_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # Tab 控件
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        
        # 行情中心 Tab
        market_tab = self.create_market_tab()
        self.tabs.addTab(market_tab, "📈 行情中心")
        
        # AI 选股 Tab
        ai_tab = self.create_ai_selector_tab()
        self.tabs.addTab(ai_tab, "🤖 AI 智能选股")
        
        # 行业板块 Tab
        industry_tab = self.create_industry_tab()
        self.tabs.addTab(industry_tab, "🏭 行业板块")
        
        # 概念板块 Tab
        concept_tab = self.create_concept_tab()
        self.tabs.addTab(concept_tab, "💡 概念板块")
        
        # 财务分析 Tab
        finance_tab = self.create_finance_tab()
        self.tabs.addTab(finance_tab, "💰 财务分析")
        
        # 股东分析 Tab
        holder_tab = self.create_holder_tab()
        self.tabs.addTab(holder_tab, "👥 股东分析")
        
        # 系统设置 Tab
        settings_tab = self.create_settings_tab()
        self.tabs.addTab(settings_tab, "⚙ 系统设置")
        
        # 状态栏
        self.statusBar().showMessage("就绪 | 数据源：AKShare | AI: " + settings.ai_provider)
    
    def create_market_tab(self):
        """创建行情中心 Tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 搜索框
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入股票代码或名称搜索...")
        search_btn = QPushButton("搜索")
        search_btn.clicked.connect(self.search_stock)
        refresh_btn = QPushButton("刷新行情")
        refresh_btn.clicked.connect(self.load_market_data)
        
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(search_btn)
        search_layout.addWidget(refresh_btn)
        layout.addLayout(search_layout)
        
        # 股票表格
        self.stock_table = QTableWidget()
        self.stock_table.setColumnCount(14)
        self.stock_table.setHorizontalHeaderLabels([
            '代码', '名称', '最新价', '涨跌幅%', '涨跌额', '成交量', '成交额',
            '换手率%', 'PE', 'PB', '总市值', '流通市值', '60 日涨跌%', '年初至今%'
        ])
        self.stock_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.stock_table.setAlternatingRowColors(True)
        self.stock_table.itemDoubleClicked.connect(self.on_stock_double_clicked)
        layout.addWidget(self.stock_table)
        
        return widget
    
    def create_ai_selector_tab(self):
        """创建 AI 选股 Tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 自然语言输入
        nl_label = QLabel("自然语言选股（例如：找出 ROE 大于 15%，净利润增长超过 20%，股东人数连续下降的股票）")
        layout.addWidget(nl_label)
        
        self.nl_input = QLineEdit()
        self.nl_input.setPlaceholderText("输入选股条件...")
        self.nl_input.returnPressed.connect(self.run_ai_screening)
        layout.addWidget(self.nl_input)
        
        # 投资风格选择
        style_layout = QHBoxLayout()
        style_layout.addWidget(QLabel("投资风格:"))
        self.style_buttons = {}
        for style in ['成长型', '价值型', '趋势型', '低估值', '综合型']:
            btn = QPushButton(style)
            btn.setCheckable(True)
            self.style_buttons[style] = btn
            style_layout.addWidget(btn)
        self.style_buttons['综合型'].setChecked(True)
        layout.addLayout(style_layout)
        
        # 权重配置
        weight_layout = QHBoxLayout()
        weight_layout.addWidget(QLabel("AI 分析权重：基本面 30% | 趋势 25% | 估值 20% | 行业 15% | 筹码 10%"))
        layout.addLayout(weight_layout)
        
        # 开始按钮
        screen_btn = QPushButton("🚀 开始 AI 选股")
        screen_btn.clicked.connect(self.run_ai_screening)
        layout.addWidget(screen_btn)
        
        # 结果表格
        self.ai_result_table = QTableWidget()
        self.ai_result_table.setColumnCount(7)
        self.ai_result_table.setHorizontalHeaderLabels([
            '代码', '名称', '综合评分', '基本面', '趋势', '估值', 'AI 评级'
        ])
        self.ai_result_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.ai_result_table)
        
        # AI 解读区域
        ai_label = QLabel("AI 综合分析:")
        layout.addWidget(ai_label)
        
        self.ai_analysis_text = QLabel("")
        self.ai_analysis_text.setWordWrap(True)
        self.ai_analysis_text.setStyleSheet("QLabel { padding: 10px; background-color: #f5f5f5; border-radius: 5px; }")
        layout.addWidget(self.ai_analysis_text)
        
        return widget
    
    def create_industry_tab(self):
        """创建行业板块 Tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        label = QLabel("行业板块分析（开发中）")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        return widget
    
    def create_concept_tab(self):
        """创建概念板块 Tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        label = QLabel("概念板块分析（开发中）")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        return widget
    
    def create_finance_tab(self):
        """创建财务分析 Tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        label = QLabel("财务数据分析（开发中）")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        return widget
    
    def create_holder_tab(self):
        """创建股东分析 Tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        label = QLabel("股东筹码分析（开发中）")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        return widget
    
    def create_settings_tab(self):
        """创建系统设置 Tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # AI 配置
        ai_group = QLabel("AI 服务配置")
        layout.addWidget(ai_group)
        
        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("输入 API Key")
        self.api_key_input.setText(settings.ai_api_key)
        layout.addWidget(self.api_key_input)
        
        self.base_url_input = QLineEdit()
        self.base_url_input.setPlaceholderText("API Base URL")
        self.base_url_input.setText(settings.ai_base_url)
        layout.addWidget(self.base_url_input)
        
        self.model_input = QLineEdit()
        self.model_input.setPlaceholderText("模型名称")
        self.model_input.setText(settings.ai_model)
        layout.addWidget(self.model_input)
        
        test_btn = QPushButton("测试连接")
        test_btn.clicked.connect(self.test_ai_connection)
        layout.addWidget(test_btn)
        
        save_btn = QPushButton("保存配置")
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)
        
        layout.addStretch()
        return widget
    
    def load_market_data(self):
        """加载市场数据"""
        self.statusBar().showMessage("正在获取行情数据...")
        
        self.worker = DataWorker(ak_client.get_stock_spot)
        self.worker.moveToThread(self.worker_thread)
        self.worker.data_ready.connect(self.on_market_data_loaded)
        self.worker.error_occurred.connect(self.on_data_error)
        
        self.worker_thread.started.connect(self.worker.run)
        self.worker_thread.start()
    
    def on_market_data_loaded(self, df):
        """市场数据加载完成"""
        if df is None or len(df) == 0:
            self.statusBar().showMessage("数据获取失败")
            return
        
        self.stock_table.setRowCount(len(df))
        
        for i, (_, row) in enumerate(df.iterrows()):
            code = str(row.get('代码', ''))
            name = str(row.get('名称', ''))
            price = row.get('最新价', 0)
            change_pct = row.get('涨跌幅', 0)
            
            self.stock_table.setItem(i, 0, QTableWidgetItem(code))
            self.stock_table.setItem(i, 1, QTableWidgetItem(name))
            self.stock_table.setItem(i, 2, QTableWidgetItem(f"{price:.2f}" if price else "-"))
            
            # 涨跌幅着色
            change_item = QTableWidgetItem(f"{change_pct:.2f}%" if change_pct else "-")
            if change_pct > 0:
                change_item.setForeground(Qt.GlobalColor.darkGreen)
            elif change_pct < 0:
                change_item.setForeground(Qt.GlobalColor.red)
            self.stock_table.setItem(i, 3, change_item)
            
            # 填充其他列
            for j, col in enumerate(['涨跌额', '成交量', '成交额', '换手率', '市盈率', '市净率', '总市值', '流通市值'], start=4):
                val = row.get(col, 0)
                self.stock_table.setItem(i, j, QTableWidgetItem(f"{val:.2f}" if val and isinstance(val, (int, float)) else "-"))
        
        self.statusBar().showMessage(f"行情数据已更新 | 共{len(df)}只股票")
    
    def on_data_error(self, error_msg):
        """数据加载错误"""
        self.statusBar().showMessage(f"错误：{error_msg}")
        QMessageBox.warning(self, "数据错误", error_msg)
    
    def search_stock(self):
        """搜索股票"""
        keyword = self.search_input.text().strip()
        if not keyword:
            return
        
        # 简单过滤表格
        found = False
        for i in range(self.stock_table.rowCount()):
            code_item = self.stock_table.item(i, 0)
            name_item = self.stock_table.item(i, 1)
            code = code_item.text() if code_item else ""
            name = name_item.text() if name_item else ""
            
            if keyword in code or keyword in name:
                self.stock_table.selectRow(i)
                self.stock_table.scrollToItem(self.stock_table.item(i, 0))
                found = True
                break
        
        if not found:
            QMessageBox.information(self, "搜索结果", f"未找到包含'{keyword}'的股票")
    
    def on_stock_double_clicked(self, item):
        """股票双击事件"""
        row = item.row()
        code_item = self.stock_table.item(row, 0)
        name_item = self.stock_table.item(row, 1)
        
        if code_item:
            code = code_item.text()
            name = name_item.text() if name_item else ""
            QMessageBox.information(self, "个股详情", f"代码：{code}\n名称：{name}\n\nK 线和详细分析功能开发中...")
    
    def run_ai_screening(self):
        """运行 AI 选股"""
        query = self.nl_input.text().strip()
        if not query:
            QMessageBox.warning(self, "提示", "请输入选股条件")
            return
        
        # 解析自然语言
        conditions = nlp_parser.parse_query(query)
        
        # 显示解析结果
        cond_text = "筛选条件:\n"
        for c in conditions.get('conditions', []):
            cond_text += f"- {c['field']} {c['operator']} {c['value']}\n"
        
        # 模拟选股结果（实际应从数据库筛选）
        mock_results = [
            {'code': '000001', 'name': '平安银行', 'total_score': 92, 'basic': 94, 'trend': 91, 'value': 88, 'rating': '★★★★★'},
            {'code': '600519', 'name': '贵州茅台', 'total_score': 88, 'basic': 91, 'trend': 85, 'value': 86, 'rating': '★★★★☆'},
            {'code': '300750', 'name': '宁德时代', 'total_score': 84, 'basic': 87, 'trend': 82, 'value': 91, 'rating': '★★★★☆'},
        ]
        
        self.ai_result_table.setRowCount(len(mock_results))
        for i, stock in enumerate(mock_results):
            self.ai_result_table.setItem(i, 0, QTableWidgetItem(stock['code']))
            self.ai_result_table.setItem(i, 1, QTableWidgetItem(stock['name']))
            self.ai_result_table.setItem(i, 2, QTableWidgetItem(str(stock['total_score'])))
            self.ai_result_table.setItem(i, 3, QTableWidgetItem(str(stock['basic'])))
            self.ai_result_table.setItem(i, 4, QTableWidgetItem(str(stock['trend'])))
            self.ai_result_table.setItem(i, 5, QTableWidgetItem(str(stock['value'])))
            self.ai_result_table.setItem(i, 6, QTableWidgetItem(stock['rating']))
        
        # 调用 AI 分析
        self.ai_analysis_text.setText("正在生成 AI 分析...")
        
        # 异步调用 AI
        asyncio.run(self._call_ai_analysis(cond_text, mock_results))
    
    async def _call_ai_analysis(self, conditions, stocks):
        """异步调用 AI 分析"""
        result = await self.ai_gateway.explain_screening(conditions, stocks)
        self.ai_analysis_text.setText(result if result else "AI 分析失败")
    
    def test_ai_connection(self):
        """测试 AI 连接"""
        api_key = self.api_key_input.text().strip()
        base_url = self.base_url_input.text().strip()
        model = self.model_input.text().strip()
        
        if not api_key:
            QMessageBox.warning(self, "提示", "请输入 API Key")
            return
        
        temp_gateway = AIGateway({
            'api_key': api_key,
            'base_url': base_url or 'https://api.openai.com/v1',
            'model': model or 'gpt-3.5-turbo'
        })
        
        if temp_gateway.test_connection():
            QMessageBox.information(self, "成功", "AI 服务连接正常!")
        else:
            QMessageBox.warning(self, "失败", "AI 服务连接失败，请检查配置")
    
    def save_settings(self):
        """保存设置"""
        settings.set('ai.api_key', self.api_key_input.text().strip())
        settings.set('ai.base_url', self.base_url_input.text().strip())
        settings.set('ai.model', self.model_input.text().strip())
        QMessageBox.information(self, "成功", "配置已保存")


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
