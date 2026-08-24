"""
AI 智能选股页面

包含：
- AI 综合选股
- 自然语言选股输入
- 评分结果展示
- 个股 AI 分析
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
    QPushButton, QLineEdit, QTextEdit, QTableWidget, QTableWidgetItem,
    QComboBox, QSpinBox, QDoubleSpinBox, QSlider, QProgressBar,
    QTabWidget, QSplitter, QMessageBox, QFrame, QScrollArea
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread
from PyQt6.QtGui import QFont, QColor


class AISelectorPage(QWidget):
    """AI 智能选股页面"""
    
    # 信号
    stock_selected = pyqtSignal(str)  # 股票代码选中
    
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        # 顶部：自然语言输入区
        nlp_group = self.create_nlp_section()
        layout.addWidget(nlp_group)
        
        # 中部：条件配置和结果展示
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # 条件配置区
        config_widget = self.create_config_section()
        splitter.addWidget(config_widget)
        
        # 结果展示区
        result_widget = self.create_result_section()
        splitter.addWidget(result_widget)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        
        layout.addWidget(splitter)
    
    def create_nlp_section(self) -> QGroupBox:
        """创建自然语言输入区"""
        group = QGroupBox("🤖 AI 智能选股（支持自然语言）")
        layout = QHBoxLayout(group)
        
        # 提示标签
        hint_label = QLabel("示例：找出 ROE 大于 15%，净利润增长超过 20%，股东人数下降的股票")
        hint_label.setStyleSheet("color: gray; font-size: 12px;")
        layout.addWidget(hint_label)
        
        # 输入框
        self.nlp_input = QLineEdit()
        self.nlp_input.setPlaceholderText("请输入您的选股条件...")
        self.nlp_input.setMinimumHeight(30)
        layout.addWidget(self.nlp_input)
        
        # 解析按钮
        parse_btn = QPushButton("🔍 解析并选股")
        parse_btn.clicked.connect(self.on_parse_and_select)
        layout.addWidget(parse_btn)
        
        return group
    
    def create_config_section(self) -> QWidget:
        """创建条件配置区"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(10)
        
        # 投资风格选择
        style_group = QGroupBox("投资风格")
        style_layout = QHBoxLayout(style_group)
        
        self.style_combo = QComboBox()
        self.style_combo.addItems(["综合型", "成长型", "价值型", "趋势型", "低估值"])
        self.style_combo.currentTextChanged.connect(self.on_style_changed)
        style_layout.addWidget(QLabel("风格："))
        style_layout.addWidget(self.style_combo)
        
        # 市场选择
        self.market_combo = QComboBox()
        self.market_combo.addItems(["沪深京 A 股", "沪深 A 股", "沪市主板", "深市主板", "创业板", "科创板", "北交所"])
        style_layout.addWidget(QLabel("市场："))
        style_layout.addWidget(self.market_combo)
        
        layout.addWidget(style_group)
        
        # 权重配置
        weight_group = QGroupBox("AI 分析权重配置")
        weight_layout = QVBoxLayout(weight_group)
        
        # 基本面权重
        weight_layout.addWidget(self.create_weight_slider("基本面:", 30))
        
        # 趋势权重
        weight_layout.addWidget(self.create_weight_slider("技术趋势:", 25))
        
        # 估值权重
        weight_layout.addWidget(self.create_weight_slider("估值:", 20))
        
        # 行业权重
        weight_layout.addWidget(self.create_weight_slider("行业景气:", 15))
        
        # 筹码权重
        weight_layout.addWidget(self.create_weight_slider("股东筹码:", 10))
        
        layout.addWidget(weight_group)
        
        # 开始选股按钮
        select_btn = QPushButton("🚀 开始 AI 选股")
        select_btn.setMinimumHeight(40)
        select_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-size: 16px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        select_btn.clicked.connect(self.on_start_selection)
        layout.addWidget(select_btn)
        
        return widget
    
    def create_weight_slider(self, label: str, default_value: int) -> QHBoxLayout:
        """创建权重滑块"""
        layout = QHBoxLayout()
        layout.addWidget(QLabel(label), 1)
        
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setMinimum(0)
        slider.setMaximum(50)
        slider.setValue(default_value)
        layout.addWidget(slider, 3)
        
        value_label = QLabel(f"{default_value}%")
        slider.valueChanged.connect(lambda v: value_label.setText(f"{v}%"))
        layout.addWidget(value_label, 0)
        
        return layout
    
    def create_result_section(self) -> QWidget:
        """创建结果展示区"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 结果标题
        header_layout = QHBoxLayout()
        header_layout.addWidget(QLabel("📊 AI 选股结果"))
        
        self.result_count_label = QLabel("共 0 只股票")
        self.result_count_label.setStyleSheet("color: blue; font-weight: bold;")
        header_layout.addWidget(self.result_count_label)
        
        header_layout.addStretch()
        
        # 导出按钮
        export_btn = QPushButton("导出结果")
        export_btn.clicked.connect(self.on_export)
        header_layout.addWidget(export_btn)
        
        layout.addLayout(header_layout)
        
        # 结果表格
        self.result_table = QTableWidget()
        self.result_table.setColumnCount(8)
        self.result_table.setHorizontalHeaderLabels([
            "股票代码", "股票名称", "综合评分", "基本面", "趋势", 
            "估值", "筹码", "AI 评级"
        ])
        self.result_table.horizontalHeader().setStretchLastSection(True)
        self.result_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.result_table.doubleClicked.connect(self.on_table_double_clicked)
        layout.addWidget(self.result_table)
        
        # AI 解读区
        ai_group = QGroupBox("🤖 AI 解读")
        ai_layout = QVBoxLayout(ai_group)
        
        self.ai_analysis_text = QTextEdit()
        self.ai_analysis_text.setReadOnly(True)
        self.ai_analysis_text.setMinimumHeight(100)
        ai_layout.addWidget(self.ai_analysis_text)
        
        layout.addWidget(ai_group)
        
        return widget
    
    def on_parse_and_select(self):
        """处理自然语言解析并选股"""
        query = self.nlp_input.text().strip()
        if not query:
            QMessageBox.warning(self, "提示", "请输入选股条件")
            return
        
        # TODO: 调用 NLP 解析器
        # TODO: 执行筛选
        # TODO: 计算评分
        # TODO: 显示结果
        
        QMessageBox.information(self, "提示", f"解析查询：{query}\n\n（实际功能需要连接 AKShare 数据源）")
    
    def on_style_changed(self, style: str):
        """投资风格变化时自动调整权重"""
        weights = {
            "综合型": [30, 25, 20, 15, 10],
            "成长型": [40, 25, 15, 10, 10],
            "价值型": [35, 15, 30, 10, 10],
            "趋势型": [20, 40, 20, 10, 10],
            "低估值": [25, 20, 35, 10, 10],
        }
        
        # TODO: 更新滑块值
        print(f"风格切换：{style}, 权重：{weights.get(style, weights['综合型'])}")
    
    def on_start_selection(self):
        """开始选股"""
        # TODO: 获取配置
        # TODO: 执行筛选
        # TODO: 计算评分
        # TODO: AI 分析
        
        # 模拟数据
        self.populate_mock_results()
    
    def populate_mock_results(self):
        """填充模拟结果"""
        mock_data = [
            ("000001", "平安银行", 92, 94, 91, 88, 93, "强烈推荐"),
            ("600519", "贵州茅台", 89, 95, 82, 78, 91, "推荐"),
            ("300750", "宁德时代", 87, 91, 88, 80, 85, "推荐"),
            ("000858", "五粮液", 85, 88, 80, 85, 82, "推荐"),
            ("601318", "中国平安", 83, 85, 78, 88, 80, "持有"),
        ]
        
        self.result_table.setRowCount(len(mock_data))
        
        for i, row in enumerate(mock_data):
            self.result_table.setItem(i, 0, QTableWidgetItem(row[0]))
            self.result_table.setItem(i, 1, QTableWidgetItem(row[1]))
            
            # 综合评分
            score_item = QTableWidgetItem(str(row[2]))
            score_item.setForeground(QColor("#2196F3" if row[2] >= 80 else "#FF9800"))
            self.result_table.setItem(i, 2, score_item)
            
            # 各维度评分
            for j, score in enumerate(row[3:7]):
                item = QTableWidgetItem(str(score))
                item.setForeground(QColor("#4CAF50" if score >= 85 else 
                                         "#FF9800" if score >= 70 else "#F44336"))
                self.result_table.setItem(i, j + 3, item)
            
            # 评级
            rating_item = QTableWidgetItem(row[7])
            if row[7] == "强烈推荐":
                rating_item.setForeground(QColor("#E91E63"))
            elif row[7] == "推荐":
                rating_item.setForeground(QColor("#4CAF50"))
            else:
                rating_item.setForeground(QColor("#FF9800"))
            self.result_table.setItem(i, 7, rating_item)
        
        self.result_count_label.setText(f"共 {len(mock_data)} 只股票")
        
        # AI 解读
        self.ai_analysis_text.setText("""【选股逻辑】
本次选股基于您设定的条件，通过量化模型筛选出综合评分较高的股票。

【共同特点】
1. 基本面稳健：ROE 普遍高于 15%，盈利能力强
2. 成长性良好：净利润增长率多数超过 20%
3. 估值合理：PE 处于历史中低位
4. 筹码集中：股东人数呈下降趋势

【风险提示】
1. 市场整体波动风险
2. 行业政策变化风险
3. 个股业绩不及预期风险

【建议】
重点关注基本面评分高、估值合理的标的，分批建仓，设置止损。""")
    
    def on_table_double_clicked(self, index):
        """表格双击事件"""
        row = index.row()
        code_item = self.result_table.item(row, 0)
        if code_item:
            stock_code = code_item.text()
            self.stock_selected.emit(stock_code)
    
    def on_export(self):
        """导出结果"""
        QMessageBox.information(self, "提示", "导出功能开发中...")


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    window = AISelectorPage()
    window.show()
    sys.exit(app.exec())
