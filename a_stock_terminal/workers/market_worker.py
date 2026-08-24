"""
市场数据获取 Worker 线程
"""
from PyQt6.QtCore import QThread, pyqtSignal
import pandas as pd
from services.market_service import MarketService
from utils.logger import get_logger

logger = get_logger(__name__)


class MarketWorker(QThread):
    """市场数据获取线程"""
    
    # 信号定义
    data_ready = pyqtSignal(pd.DataFrame)  # 数据就绪
    overview_ready = pyqtSignal(dict)      # 市场概览就绪
    error_occurred = pyqtSignal(str)       # 错误发生
    finished_signal = pyqtSignal()         # 完成
    
    def __init__(self, task_type: str = 'spot', filters: dict = None):
        super().__init__()
        self.task_type = task_type
        self.filters = filters or {}
        self.service = MarketService()
    
    def run(self):
        try:
            if self.task_type == 'spot':
                # 获取实时行情
                df = self.service.get_all_stocks()
                if not df.empty and self.filters:
                    df = self.service.filter_stocks(df, **self.filters)
                self.data_ready.emit(df)
            
            elif self.task_type == 'overview':
                # 获取市场概览
                overview = self.service.get_market_overview()
                self.overview_ready.emit(overview)
            
            elif self.task_type == 'search':
                keyword = self.filters.get('keyword', '')
                df = self.service.get_all_stocks()
                if not df.empty and keyword:
                    df = self.service.search_stock(keyword, df)
                self.data_ready.emit(df)
            
            self.finished_signal.emit()
            
        except Exception as e:
            logger.error(f"MarketWorker 错误：{e}")
            self.error_occurred.emit(str(e))
            self.finished_signal.emit()
