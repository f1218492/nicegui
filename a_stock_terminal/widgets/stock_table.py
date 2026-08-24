"""
股票表格组件
"""
from PyQt6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView, QMenu
from PyQt6.QtGui import QAction, QColor
from PyQt6.QtCore import Qt, pyqtSignal
import pandas as pd
from utils.formatter import format_price, format_pct, format_volume, format_amount, format_market_cap, format_number
from utils.logger import get_logger

logger = get_logger(__name__)


class StockTable(QTableWidget):
    """股票行情表格"""
    
    stock_selected = pyqtSignal(str, str)  # code, name
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._data: pd.DataFrame = pd.DataFrame()
        self._setup_ui()
    
    def _setup_ui(self):
        """初始化 UI"""
        self.setColumnCount(12)
        self.setHorizontalHeaderLabels([
            '代码', '名称', '最新价', '涨跌额', '涨幅%', 
            '成交量', '成交额', '换手率%', 'PE', 'PB', 
            '总市值', '流通市值'
        ])
        
        # 表头设置
        header = self.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setStretchLastSection(False)
        header.setMinimumSectionSize(60)
        
        # 默认列宽
        column_widths = [80, 80, 70, 70, 70, 80, 80, 70, 60, 60, 90, 90]
        for i, width in enumerate(column_widths):
            self.setColumnWidth(i, width)
        
        # 行高
        self.verticalHeader().setDefaultSectionSize(32)
        
        # 选择行为
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        
        # 启用排序
        self.setSortingEnabled(True)
        
        # 双击信号
        self.doubleClicked.connect(self._on_double_click)
        
        # 上下文菜单
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)
    
    def set_data(self, df: pd.DataFrame):
        """设置表格数据"""
        self._data = df
        
        if df.empty:
            self.setRowCount(0)
            return
        
        self.setRowCount(len(df))
        self.setSortingEnabled(False)  # 填充数据时禁用排序
        
        for row_idx, (_, row) in enumerate(df.iterrows()):
            # 代码
            item = QTableWidgetItem(str(row.get('代码', '')))
            item.setForeground(Qt.GlobalColor.darkBlue)
            self.setItem(row_idx, 0, item)
            
            # 名称
            item = QTableWidgetItem(str(row.get('名称', '')))
            self.setItem(row_idx, 1, item)
            
            # 最新价
            price = row.get('最新价', 0)
            item = QTableWidgetItem(format_price(price))
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.setItem(row_idx, 2, item)
            
            # 涨跌额
            change = row.get('涨跌额', 0)
            item = QTableWidgetItem(format_price(change))
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._set_color_by_value(item, change)
            self.setItem(row_idx, 3, item)
            
            # 涨幅
            pct = row.get('涨幅', 0)
            item = QTableWidgetItem(format_pct(pct))
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self._set_color_by_value(item, pct)
            self.setItem(row_idx, 4, item)
            
            # 成交量
            volume = row.get('成交量', 0)
            item = QTableWidgetItem(format_volume(volume))
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.setItem(row_idx, 5, item)
            
            # 成交额
            amount = row.get('成交额', 0)
            item = QTableWidgetItem(format_amount(amount))
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.setItem(row_idx, 6, item)
            
            # 换手率
            turnover = row.get('换手率', 0)
            item = QTableWidgetItem(format_number(turnover))
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.setItem(row_idx, 7, item)
            
            # PE
            pe = row.get('市盈率 - 动态', 0)
            item = QTableWidgetItem(format_number(pe))
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.setItem(row_idx, 8, item)
            
            # PB
            pb = row.get('市净率', 0)
            item = QTableWidgetItem(format_number(pb))
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.setItem(row_idx, 9, item)
            
            # 总市值
            market_cap = row.get('总市值', 0)
            item = QTableWidgetItem(format_market_cap(market_cap))
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.setItem(row_idx, 10, item)
            
            # 流通市值
            float_cap = row.get('流通市值', 0)
            item = QTableWidgetItem(format_market_cap(float_cap))
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.setItem(row_idx, 11, item)
        
        self.setSortingEnabled(True)
    
    def _set_color_by_value(self, item: QTableWidgetItem, value: float):
        """根据值设置颜色（红涨绿跌）"""
        if value > 0:
            item.setForeground(QColor(220, 20, 60))  # 红色
        elif value < 0:
            item.setForeground(QColor(0, 128, 0))    # 绿色
        else:
            item.setForeground(Qt.GlobalColor.black)
    
    def _on_double_click(self):
        """双击事件"""
        row = self.currentRow()
        if row >= 0 and row < len(self._data):
            code = str(self._data.iloc[row].get('代码', ''))
            name = str(self._data.iloc[row].get('名称', ''))
            self.stock_selected.emit(code, name)
    
    def _show_context_menu(self, pos):
        """显示右键菜单"""
        row = self.rowAt(pos.y())
        if row < 0:
            return
        
        menu = QMenu(self)
        
        view_action = QAction("查看个股详情", self)
        view_action.triggered.connect(lambda: self._on_double_click())
        menu.addAction(view_action)
        
        code = str(self._data.iloc[row].get('代码', ''))
        name = str(self._data.iloc[row].get('名称', ''))
        
        copy_action = QAction(f"复制代码：{code}", self)
        copy_action.triggered.connect(lambda: self._copy_to_clipboard(code))
        menu.addAction(copy_action)
        
        menu.exec_(self.viewport().mapToGlobal(pos))
    
    def _copy_to_clipboard(self, text: str):
        """复制到剪贴板"""
        from PyQt6.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        clipboard.setText(text)
    
    def get_selected_stock(self) -> tuple:
        """获取选中的股票"""
        row = self.currentRow()
        if row >= 0 and row < len(self._data):
            code = str(self._data.iloc[row].get('代码', ''))
            name = str(self._data.iloc[row].get('名称', ''))
            return code, name
        return '', ''
