"""
主窗口
包含菜单栏、工具栏、状态栏和中央工作区
"""
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QMenuBar, QMenu, QStatusBar, QToolBar,
    QTabWidget, QSplitter, QLabel, QPushButton,
    QFrame, QSizePolicy
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QAction, QIcon, QFont

import logging

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("A 股智能量化分析终端")
        self.setMinimumSize(1280, 800)
        
        # 初始化 UI
        self._init_menu_bar()
        self._init_tool_bar()
        self._init_central_widget()
        self._init_status_bar()
        
        # 应用样式
        self._apply_styles()
        
        logger.info("主窗口初始化完成")
    
    def _init_menu_bar(self):
        """初始化菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu("文件 (&F)")
        
        exit_action = QAction("退出 (&X)", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 数据菜单
        data_menu = menubar.addMenu("数据 (&D)")
        
        update_action = QAction("更新数据 (&U)", self)
        update_action.setShortcut("F5")
        data_menu.addAction(update_action)
        
        # 分析菜单
        analysis_menu = menubar.addMenu("分析 (&A)")
        
        stock_analysis_action = QAction("个股分析 (&S)", self)
        analysis_menu.addAction(stock_analysis_action)
        
        industry_action = QAction("行业分析 (&I)", self)
        analysis_menu.addAction(industry_action)
        
        concept_action = QAction("概念分析 (&C)", self)
        analysis_menu.addAction(concept_action)
        
        screening_action = QAction("智能选股 (&N)", self)
        screening_action.setShortcut("Ctrl+N")
        analysis_menu.addAction(screening_action)
        
        # AI 菜单
        ai_menu = menubar.addMenu("AI(&A)")
        
        chat_action = QAction("AI 对话 (&C)", self)
        ai_menu.addAction(chat_action)
        
        # 设置菜单
        settings_menu = menubar.addMenu("设置 (&S)")
        
        config_action = QAction("配置 (&C)", self)
        settings_menu.addAction(config_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu("帮助 (&H)")
        
        about_action = QAction("关于 (&A)", self)
        help_menu.addAction(about_action)
    
    def _init_tool_bar(self):
        """初始化工具栏"""
        toolbar = QToolBar("主工具栏")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(24, 24))
        self.addToolBar(toolbar)
        
        # 添加常用工具按钮（占位）
        btn_update = QPushButton("🔄 更新")
        btn_update.setToolTip("更新行情数据")
        toolbar.addWidget(btn_update)
        
        toolbar.addSeparator()
        
        btn_screen = QPushButton("🔍 选股")
        btn_screen.setToolTip("智能选股")
        toolbar.addWidget(btn_screen)
        
        toolbar.addSeparator()
        
        btn_ai = QPushButton("🤖 AI")
        btn_ai.setToolTip("AI 分析")
        toolbar.addWidget(btn_ai)
    
    def _init_central_widget(self):
        """初始化中央工作区"""
        central = QWidget()
        self.setCentralWidget(central)
        
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 创建标签页
        tabs = QTabWidget()
        
        # 首页 Tab
        home_tab = self._create_home_tab()
        tabs.addTab(home_tab, "📊 首页")
        
        # 行情 Tab
        quote_tab = self._create_quote_tab()
        tabs.addTab(quote_tab, "📈 行情")
        
        # 选股 Tab
        screen_tab = self._create_screen_tab()
        tabs.addTab(screen_tab, "🎯 选股")
        
        # 行业 Tab
        industry_tab = self._create_industry_tab()
        tabs.addTab(industry_tab, "🏭 行业")
        
        # 概念 Tab
        concept_tab = self._create_concept_tab()
        tabs.addTab(concept_tab, "💡 概念")
        
        # AI 对话 Tab
        ai_tab = self._create_ai_tab()
        tabs.addTab(ai_tab, "🤖 AI")
        
        layout.addWidget(tabs)
    
    def _create_home_tab(self) -> QWidget:
        """创建首页 Tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 市场概览区域
        overview_frame = QFrame()
        overview_frame.setObjectName("overviewFrame")
        overview_layout = QHBoxLayout(overview_frame)
        
        # 上证指数卡片
        sh_card = self._create_market_card("上证指数", "3052.14", "+0.85%", "#d32f2f")
        overview_layout.addWidget(sh_card)
        
        # 深证成指卡片
        sz_card = self._create_market_card("深证成指", "9623.45", "+1.12%", "#d32f2f")
        overview_layout.addWidget(sz_card)
        
        # 创业板指卡片
        cyb_card = self._create_market_card("创业板指", "1876.32", "+1.45%", "#d32f2f")
        overview_layout.addWidget(cyb_card)
        
        # 北证 50 卡片
        bj_card = self._create_market_card("北证 50", "785.21", "-0.32%", "#2e7d32")
        overview_layout.addWidget(bj_card)
        
        layout.addWidget(overview_frame)
        
        # 占位内容
        placeholder = QLabel("欢迎使用 A 股智能量化分析终端\n\n请在上方标签页选择功能模块")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        placeholder.setFont(QFont("Microsoft YaHei", 14))
        layout.addWidget(placeholder)
        
        return widget
    
    def _create_market_card(self, name: str, value: str, change: str, color: str) -> QFrame:
        """创建市场卡片"""
        card = QFrame()
        card.setObjectName("marketCard")
        card.setMinimumSize(200, 100)
        card.setMaximumHeight(120)
        
        layout = QVBoxLayout(card)
        
        label_name = QLabel(name)
        label_name.setFont(QFont("Microsoft YaHei", 11))
        layout.addWidget(label_name)
        
        label_value = QLabel(value)
        label_value.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        layout.addWidget(label_value)
        
        label_change = QLabel(change)
        label_change.setFont(QFont("Arial", 12))
        label_change.setStyleSheet(f"color: {color};")
        layout.addWidget(label_change)
        
        return card
    
    def _create_quote_tab(self) -> QWidget:
        """创建行情 Tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        label = QLabel("行情页面 - 待实现\n\n显示实时行情列表、K 线图等")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setFont(QFont("Microsoft YaHei", 12))
        layout.addWidget(label)
        
        return widget
    
    def _create_screen_tab(self) -> QWidget:
        """创建选股 Tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        label = QLabel("智能选股页面 - 待实现\n\n支持自然语言选股条件输入")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setFont(QFont("Microsoft YaHei", 12))
        layout.addWidget(label)
        
        return widget
    
    def _create_industry_tab(self) -> QWidget:
        """创建行业 Tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        label = QLabel("行业分析页面 - 待实现\n\n显示行业板块排行、成分股等")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setFont(QFont("Microsoft YaHei", 12))
        layout.addWidget(label)
        
        return widget
    
    def _create_concept_tab(self) -> QWidget:
        """创建概念 Tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        label = QLabel("概念分析页面 - 待实现\n\n显示概念板块排行、热度等")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setFont(QFont("Microsoft YaHei", 12))
        layout.addWidget(label)
        
        return widget
    
    def _create_ai_tab(self) -> QWidget:
        """创建 AI Tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        label = QLabel("AI 对话页面 - 待实现\n\n与 AI 分析师对话，获取投资建议")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setFont(QFont("Microsoft YaHei", 12))
        layout.addWidget(label)
        
        return widget
    
    def _init_status_bar(self):
        """初始化状态栏"""
        statusbar = QStatusBar()
        self.setStatusBar(statusbar)
        
        # 左侧状态
        status_left = QLabel("就绪")
        statusbar.addWidget(status_left)
        
        statusbar.addPermanentWidget(QLabel("|"))
        
        # 数据源状态
        status_data = QLabel("数据源：AKShare")
        statusbar.addPermanentWidget(status_data)
        
        statusbar.addPermanentWidget(QLabel("|"))
        
        # AI 状态
        status_ai = QLabel("AI: 未配置")
        statusbar.addPermanentWidget(status_ai)
        
        statusbar.addPermanentWidget(QLabel("|"))
        
        # 时间
        from datetime import datetime
        status_time = QLabel(datetime.now().strftime("%Y-%m-%d %H:%M"))
        statusbar.addPermanentWidget(status_time)
    
    def _apply_styles(self):
        """应用样式表"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            
            QMenuBar {
                background-color: #ffffff;
                border-bottom: 1px solid #e0e0e0;
            }
            
            QMenuBar::item:selected {
                background-color: #e3f2fd;
            }
            
            QMenu {
                background-color: #ffffff;
                border: 1px solid #e0e0e0;
            }
            
            QMenu::item:selected {
                background-color: #e3f2fd;
            }
            
            QToolBar {
                background-color: #ffffff;
                border-bottom: 1px solid #e0e0e0;
                padding: 4px;
            }
            
            QTabWidget::pane {
                border: none;
                background-color: #ffffff;
            }
            
            QTabBar::tab {
                background-color: #f5f5f5;
                border: 1px solid #e0e0e0;
                border-bottom: none;
                padding: 8px 16px;
                margin-right: 2px;
            }
            
            QTabBar::tab:selected {
                background-color: #ffffff;
                border-top: 2px solid #1976d2;
            }
            
            QFrame#overviewFrame {
                background-color: #ffffff;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                margin: 8px;
            }
            
            QFrame#marketCard {
                background-color: #fafafa;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 8px;
            }
            
            QPushButton {
                background-color: #1976d2;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 12px;
            }
            
            QPushButton:hover {
                background-color: #1565c0;
            }
            
            QStatusBar {
                background-color: #ffffff;
                border-top: 1px solid #e0e0e0;
            }
        """)
