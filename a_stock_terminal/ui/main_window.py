"""
主窗口
"""
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QTreeWidget, QTreeWidgetItem, QStackedWidget,
    QLabel, QPushButton, QLineEdit, QFrame, QSplitter,
    QMessageBox, QProgressBar, QStatusBar
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QIcon

import pandas as pd
from widgets.stock_table import StockTable
from widgets.kline_chart import KLineChart
from workers.market_worker import MarketWorker
from workers.history_worker import HistoryWorker
from services.market_service import MarketService
from utils.formatter import format_price, format_pct
from utils.logger import get_logger

logger = get_logger(__name__)


class MainWindow(QMainWindow):
    """主窗口"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("A 股数据分析终端")
        self.setMinimumSize(1200, 800)
        
        self._current_stock_code = ''
        self._current_stock_name = ''
        self._market_data: pd.DataFrame = pd.DataFrame()
        
        self._setup_ui()
        self._setup_timers()
        self._load_initial_data()
    
    def _setup_ui(self):
        """初始化 UI"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # 顶部工具栏
        toolbar = self._create_toolbar()
        main_layout.addWidget(toolbar)
        
        # 市场概览
        overview = self._create_overview_panel()
        main_layout.addWidget(overview)
        
        # 主内容区域
        content = self._create_content_area()
        main_layout.addWidget(content)
        
        # 状态栏
        self.statusBar().showMessage("就绪")
    
    def _create_toolbar(self) -> QWidget:
        """创建工具栏"""
        toolbar = QFrame()
        toolbar.setFrameStyle(QFrame.Shape.StyledPanel)
        layout = QHBoxLayout(toolbar)
        
        # 标题
        title = QLabel("📈 A 股数据分析终端")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        layout.addWidget(title)
        
        layout.addStretch()
        
        # 搜索框
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入股票代码或名称...")
        self.search_input.setFixedWidth(200)
        self.search_input.returnPressed.connect(self._on_search)
        layout.addWidget(self.search_input)
        
        # 搜索按钮
        search_btn = QPushButton("搜索")
        search_btn.clicked.connect(self._on_search)
        layout.addWidget(search_btn)
        
        # 刷新按钮
        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.clicked.connect(self._on_refresh)
        layout.addWidget(refresh_btn)
        
        return toolbar
    
    def _create_overview_panel(self) -> QWidget:
        """创建市场概览面板"""
        panel = QFrame()
        panel.setFrameStyle(QFrame.Shape.Box)
        layout = QHBoxLayout(panel)
        
        # 上证指数
        self.sh_label = QLabel("上证指数：--")
        self.sh_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(self.sh_label)
        
        # 深证成指
        self.sz_label = QLabel("深证成指：--")
        self.sz_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(self.sz_label)
        
        # 创业板指
        self.cyb_label = QLabel("创业板指：--")
        self.cyb_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(self.cyb_label)
        
        layout.addStretch()
        
        # 最后更新时间
        self.time_label = QLabel("")
        layout.addWidget(self.time_label)
        
        return panel
    
    def _create_content_area(self) -> QWidget:
        """创建内容区域"""
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧导航
        left_panel = self._create_left_panel()
        splitter.addWidget(left_panel)
        splitter.setStretchFactor(0, 1)
        
        # 右侧内容
        right_panel = self._create_right_panel()
        splitter.addWidget(right_panel)
        splitter.setStretchFactor(1, 4)
        
        return splitter
    
    def _create_left_panel(self) -> QWidget:
        """创建左侧导航面板"""
        panel = QFrame()
        panel.setFrameStyle(QFrame.Shape.StyledPanel)
        layout = QVBoxLayout(panel)
        
        # 导航树
        self.nav_tree = QTreeWidget()
        self.nav_tree.setHeaderLabel("功能导航")
        self.nav_tree.setExpandsOnDoubleClick(False)
        
        # 行情菜单
        market_item = QTreeWidgetItem(["📊 行情"])
        market_item.addChild(QTreeWidgetItem(["全部 A 股"]))
        market_item.addChild(QTreeWidgetItem(["沪 A"]))
        market_item.addChild(QTreeWidgetItem(["深 A"]))
        market_item.addChild(QTreeWidgetItem(["创业板"]))
        market_item.addChild(QTreeWidgetItem(["科创板"]))
        market_item.addChild(QTreeWidgetItem(["北交所"]))
        self.nav_tree.addTopLevelItem(market_item)
        
        # 行业板块
        industry_item = QTreeWidgetItem(["🏭 行业板块"])
        industry_item.addChild(QTreeWidgetItem(["行业排行"]))
        industry_item.addChild(QTreeWidgetItem(["行业成分"]))
        self.nav_tree.addTopLevelItem(industry_item)
        
        # 概念板块
        concept_item = QTreeWidgetItem(["💡 概念板块"])
        concept_item.addChild(QTreeWidgetItem(["概念排行"]))
        concept_item.addChild(QTreeWidgetItem(["概念成分"]))
        self.nav_tree.addTopLevelItem(concept_item)
        
        # 财务分析
        finance_item = QTreeWidgetItem(["💰 财务分析"])
        finance_item.addChild(QTreeWidgetItem(["财务指标"]))
        finance_item.addChild(QTreeWidgetItem(["利润表"]))
        finance_item.addChild(QTreeWidgetItem(["资产负债表"]))
        finance_item.addChild(QTreeWidgetItem(["现金流量表"]))
        self.nav_tree.addTopLevelItem(finance_item)
        
        # 股东分析
        holder_item = QTreeWidgetItem(["👥 股东分析"])
        holder_item.addChild(QTreeWidgetItem(["股东人数"]))
        holder_item.addChild(QTreeWidgetItem(["十大股东"]))
        self.nav_tree.addTopLevelItem(holder_item)
        
        self.nav_tree.itemClicked.connect(self._on_nav_clicked)
        layout.addWidget(self.nav_tree)
        
        return panel
    
    def _create_right_panel(self) -> QWidget:
        """创建右侧内容面板"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # 页面堆栈
        self.stack = QStackedWidget()
        
        # 行情页面
        market_page = QWidget()
        market_layout = QVBoxLayout(market_page)
        self.stock_table = StockTable()
        self.stock_table.stock_selected.connect(self._on_stock_selected)
        market_layout.addWidget(self.stock_table)
        self.stack.addWidget(market_page)
        
        # 个股详情页面
        detail_page = QWidget()
        detail_layout = QVBoxLayout(detail_page)
        
        # 股票信息
        self.stock_info_label = QLabel("")
        self.stock_info_label.setStyleSheet("font-size: 16px; font-weight: bold; padding: 10px;")
        detail_layout.addWidget(self.stock_info_label)
        
        # K 线图
        self.kline_chart = KLineChart()
        self.kline_chart.period_changed.connect(self._on_period_changed)
        self.kline_chart.adjust_changed.connect(self._on_adjust_changed)
        detail_layout.addWidget(self.kline_chart)
        
        self.stack.addWidget(detail_page)
        
        layout.addWidget(self.stack)
        
        return panel
    
    def _setup_timers(self):
        """设置定时器"""
        # 自动刷新定时器（5 分钟）
        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self._on_refresh)
        self.refresh_timer.start(300000)  # 5 分钟
    
    def _load_initial_data(self):
        """加载初始数据"""
        self.statusBar().showMessage("正在加载行情数据...")
        
        # 启动 Worker 获取行情
        self.worker = MarketWorker(task_type='spot')
        self.worker.data_ready.connect(self._on_market_data_ready)
        self.worker.overview_ready.connect(self._on_overview_ready)
        self.worker.error_occurred.connect(self._on_error)
        self.worker.finished_signal.connect(lambda: self.statusBar().showMessage("就绪"))
        self.worker.start()
        
        # 获取市场概览
        self.overview_worker = MarketWorker(task_type='overview')
        self.overview_worker.overview_ready.connect(self._on_overview_ready)
        self.overview_worker.start()
    
    def _on_market_data_ready(self, df: pd.DataFrame):
        """市场数据就绪"""
        self._market_data = df
        self.stock_table.set_data(df)
        self.statusBar().showMessage(f"已加载 {len(df)} 只股票行情")
    
    def _on_overview_ready(self, overview: dict):
        """市场概览就绪"""
        from datetime import datetime
        
        if 'sh' in overview:
            sh = overview['sh']
            pct_str = format_pct(sh.get('pct_chg', 0))
            color = 'color: red;' if sh.get('pct_chg', 0) > 0 else 'color: green;'
            self.sh_label.setText(f"{sh['name']}: {format_price(sh['price'])} ({pct_str})")
            self.sh_label.setStyleSheet(f"font-size: 14px; font-weight: bold; {color}")
        
        if 'sz' in overview:
            sz = overview['sz']
            pct_str = format_pct(sz.get('pct_chg', 0))
            color = 'color: red;' if sz.get('pct_chg', 0) > 0 else 'color: green;'
            self.sz_label.setText(f"{sz['name']}: {format_price(sz['price'])} ({pct_str})")
            self.sz_label.setStyleSheet(f"font-size: 14px; font-weight: bold; {color}")
        
        if 'cyb' in overview:
            cyb = overview['cyb']
            pct_str = format_pct(cyb.get('pct_chg', 0))
            color = 'color: red;' if cyb.get('pct_chg', 0) > 0 else 'color: green;'
            self.cyb_label.setText(f"{cyb['name']}: {format_price(cyb['price'])} ({pct_str})")
            self.cyb_label.setStyleSheet(f"font-size: 14px; font-weight: bold; {color}")
        
        self.time_label.setText(datetime.now().strftime("%H:%M:%S"))
    
    def _on_stock_selected(self, code: str, name: str):
        """股票被选中"""
        self._current_stock_code = code
        self._current_stock_name = name
        
        self.stock_info_label.setText(f"{name} ({code})")
        self.stack.setCurrentIndex(1)  # 切换到详情页
        
        # 加载 K 线数据
        self._load_kline_data(code)
    
    def _load_kline_data(self, code: str):
        """加载 K 线数据"""
        self.statusBar().showMessage(f"正在加载 {code} 历史数据...")
        
        worker = HistoryWorker(symbol=code)
        worker.data_ready.connect(self.kline_chart.set_data)
        worker.error_occurred.connect(self._on_error)
        worker.finished_signal.connect(lambda: self.statusBar().showMessage("就绪"))
        worker.start()
    
    def _on_period_changed(self, period: str):
        """周期变化"""
        if self._current_stock_code:
            self._load_kline_data(self._current_stock_code)
    
    def _on_adjust_changed(self, adjust: str):
        """复权变化"""
        if self._current_stock_code:
            self._load_kline_data(self._current_stock_code)
    
    def _on_search(self):
        """搜索股票"""
        keyword = self.search_input.text().strip()
        if not keyword:
            return
        
        self.statusBar().showMessage(f"搜索：{keyword}")
        
        worker = MarketWorker(task_type='search', filters={'keyword': keyword})
        worker.data_ready.connect(self.stock_table.set_data)
        worker.error_occurred.connect(self._on_error)
        worker.finished_signal.connect(lambda: self.statusBar().showMessage("就绪"))
        worker.start()
    
    def _on_refresh(self):
        """刷新数据"""
        self.statusBar().showMessage("正在刷新数据...")
        
        worker = MarketWorker(task_type='spot')
        worker.data_ready.connect(self._on_market_data_ready)
        worker.overview_ready.connect(self._on_overview_ready)
        worker.error_occurred.connect(self._on_error)
        worker.finished_signal.connect(lambda: self.statusBar().showMessage("就绪"))
        worker.start()
    
    def _on_nav_clicked(self, item: QTreeWidgetItem, column: int):
        """导航点击"""
        text = item.text(column)
        
        if text == "全部 A 股":
            self.stack.setCurrentIndex(0)
            self._on_refresh()
        elif text in ["沪 A", "深 A", "创业板", "科创板", "北交所"]:
            self.stack.setCurrentIndex(0)
            # TODO: 实现市场筛选
            QMessageBox.information(self, "提示", f"{text}筛选功能开发中...")
        elif text in ["行业排行", "行业成分", "概念排行", "概念成分"]:
            QMessageBox.information(self, "提示", "板块功能开发中...")
        elif text in ["财务指标", "利润表", "资产负债表", "现金流量表"]:
            QMessageBox.information(self, "提示", "财务功能开发中...")
        elif text in ["股东人数", "十大股东"]:
            QMessageBox.information(self, "提示", "股东功能开发中...")
    
    def _on_error(self, error_msg: str):
        """错误处理"""
        logger.error(error_msg)
        self.statusBar().showMessage(f"错误：{error_msg}")
        QMessageBox.warning(self, "错误", error_msg)
    
    def closeEvent(self, event):
        """关闭事件"""
        self.refresh_timer.stop()
        event.accept()
