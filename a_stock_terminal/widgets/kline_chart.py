"""
K 线图组件 (使用 PyQtGraph)
"""
import pyqtgraph as pg
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QComboBox, QLabel
from PyQt6.QtCore import Qt, pyqtSignal
import pandas as pd
import numpy as np
from utils.constants import PERIOD_DAILY, PERIOD_WEEKLY, PERIOD_MONTHLY, ADJUST_QFQ, ADJUST_HFQ, ADJUST_NONE
from utils.logger import get_logger

logger = get_logger(__name__)


# 设置 K 线颜色
pg.setConfigOptions(antialias=True)
COLOR_UP = (220, 20, 60)    # 红色 - 涨
COLOR_DOWN = (0, 128, 0)     # 绿色 - 跌


class KLineChart(QWidget):
    """K 线图组件"""
    
    period_changed = pyqtSignal(str)      # 周期变化
    adjust_changed = pyqtSignal(str)      # 复权变化
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._data: pd.DataFrame = pd.DataFrame()
        self._setup_ui()
    
    def _setup_ui(self):
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 工具栏
        toolbar = QHBoxLayout()
        
        # 周期选择
        toolbar.addWidget(QLabel("周期:"))
        self.period_combo = QComboBox()
        self.period_combo.addItems(['日线', '周线', '月线'])
        self.period_combo.currentTextChanged.connect(self._on_period_changed)
        toolbar.addWidget(self.period_combo)
        
        # 复权选择
        toolbar.addWidget(QLabel("复权:"))
        self.adjust_combo = QComboBox()
        self.adjust_combo.addItems(['前复权', '后复权', '不复权'])
        self.adjust_combo.setCurrentIndex(0)
        self.adjust_combo.currentTextChanged.connect(self._on_adjust_changed)
        toolbar.addWidget(self.adjust_combo)
        
        toolbar.addStretch()
        layout.addLayout(toolbar)
        
        # K 线图
        self.kline_plot = pg.PlotWidget()
        self.kline_plot.setBackground('w')
        self.kline_plot.showGrid(x=True, y=True, alpha=0.3)
        self.kline_plot.setMouseEnabled(x=True, y=False)
        self.kline_plot.setMenuEnabled(False)
        
        # 添加十字光标
        crosshair = pg.CrosshairLabel(self.kline_plot)
        
        layout.addWidget(self.kline_plot)
        
        # 成交量图
        self.volume_plot = pg.PlotWidget()
        self.volume_plot.setBackground('w')
        self.volume_plot.showGrid(x=True, y=True, alpha=0.3)
        self.volume_plot.setMouseEnabled(x=True, y=False)
        self.volume_plot.setMenuEnabled(False)
        self.volume_plot.hideAxis('right')
        
        layout.addWidget(self.volume_plot)
    
    def set_data(self, df: pd.DataFrame):
        """设置 K 线数据"""
        self._data = df
        
        if df.empty:
            self.kline_plot.clear()
            self.volume_plot.clear()
            return
        
        self._draw_kline()
        self._draw_volume()
    
    def _draw_kline(self):
        """绘制 K 线图"""
        self.kline_plot.clear()
        
        if self._data.empty:
            return
        
        df = self._data.copy()
        
        # 确保有必要的列
        required_cols = ['开盘', '收盘', '最高', '最低']
        for col in required_cols:
            if col not in df.columns:
                logger.warning(f"缺少必要列：{col}")
                return
        
        n = len(df)
        x = np.arange(n)
        
        # 计算涨跌
        close = df['收盘'].values.astype(float)
        open_price = df['开盘'].values.astype(float)
        high = df['最高'].values.astype(float)
        low = df['最低'].values.astype(float)
        
        up = close >= open_price
        down = close < open_price
        
        # 绘制蜡烛图
        # 上涨 K 线
        up_bodies = []
        up_wicks = []
        for i in range(n):
            if up[i]:
                up_bodies.append({
                    'x': x[i],
                    'open': open_price[i],
                    'close': close[i],
                    'high': high[i],
                    'low': low[i]
                })
                up_wicks.append((x[i], low[i], x[i], high[i]))
        
        # 下跌 K 线
        down_bodies = []
        down_wicks = []
        for i in range(n):
            if down[i]:
                down_bodies.append({
                    'x': x[i],
                    'open': open_price[i],
                    'close': close[i],
                    'high': high[i],
                    'low': low[i]
                })
                down_wicks.append((x[i], low[i], x[i], high[i]))
        
        # 使用 BarGraphItem 绘制蜡烛
        if up_bodies:
            body_x = [b['x'] for b in up_bodies]
            body_open = [b['open'] for b in up_bodies]
            body_close = [b['close'] for b in up_bodies]
            body_height = [abs(c - o) for o, c in zip(body_open, body_close)]
            body_top = [min(o, c) for o, c in zip(body_open, body_close)]
            
            bodies = pg.BarGraphItem(
                x=body_x,
                height=body_height,
                y=body_top,
                width=0.6,
                brush=COLOR_UP,
                pen=COLOR_UP
            )
            self.kline_plot.addItem(bodies)
        
        if down_bodies:
            body_x = [b['x'] for b in down_bodies]
            body_open = [b['open'] for b in down_bodies]
            body_close = [b['close'] for b in down_bodies]
            body_height = [abs(c - o) for o, c in zip(body_open, body_close)]
            body_top = [min(o, c) for o, c in zip(body_open, body_close)]
            
            bodies = pg.BarGraphItem(
                x=body_x,
                height=body_height,
                y=body_top,
                width=0.6,
                brush=COLOR_DOWN,
                pen=COLOR_DOWN
            )
            self.kline_plot.addItem(bodies)
        
        # 绘制影线
        for i in range(n):
            color = COLOR_UP if up[i] else COLOR_DOWN
            wick = pg.PlotCurveItem(
                x=[x[i], x[i]],
                y=[low[i], high[i]],
                pen=pg.mkPen(color, width=1)
            )
            self.kline_plot.addItem(wick)
        
        # 设置 Y 轴范围
        all_low = min(low)
        all_high = max(high)
        padding = (all_high - all_low) * 0.1
        self.kline_plot.setYRange(all_low - padding, all_high + padding)
        
        # 设置 X 轴标签（日期）
        if '日期' in df.columns:
            dates = df['日期'].astype(str).tolist()
            axis = self.kline_plot.getAxis('bottom')
            ticks = [(i, dates[i]) for i in range(0, n, max(1, n // 10))]
            axis.setTicks([ticks])
    
    def _draw_volume(self):
        """绘制成交量图"""
        self.volume_plot.clear()
        
        if self._data.empty:
            return
        
        df = self._data.copy()
        
        if '成交量' not in df.columns:
            return
        
        n = len(df)
        x = np.arange(n)
        volume = df['成交量'].values.astype(float)
        open_price = df['开盘'].values.astype(float)
        close = df['收盘'].values.astype(float)
        
        # 根据涨跌设置颜色
        colors = []
        for i in range(n):
            if close[i] >= open_price[i]:
                colors.append(COLOR_UP)
            else:
                colors.append(COLOR_DOWN)
        
        # 绘制柱状图
        bars = pg.BarGraphItem(
            x=x,
            height=volume,
            width=0.6,
            brush=colors
        )
        self.volume_plot.addItem(bars)
        
        # 设置 Y 轴范围
        max_vol = max(volume)
        self.volume_plot.setYRange(0, max_vol * 1.1)
    
    def _on_period_changed(self, text: str):
        """周期变化"""
        period_map = {'日线': PERIOD_DAILY, '周线': PERIOD_WEEKLY, '月线': PERIOD_MONTHLY}
        period = period_map.get(text, PERIOD_DAILY)
        self.period_changed.emit(period)
    
    def _on_adjust_changed(self, text: str):
        """复权变化"""
        adjust_map = {'前复权': ADJUST_QFQ, '后复权': ADJUST_HFQ, '不复权': ADJUST_NONE}
        adjust = adjust_map.get(text, ADJUST_QFQ)
        self.adjust_changed.emit(adjust)
