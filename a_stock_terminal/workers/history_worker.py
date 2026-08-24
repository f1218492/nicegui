"""
历史行情 Worker 线程
"""
from PyQt6.QtCore import QThread, pyqtSignal
import pandas as pd
from services.history_service import HistoryService
from utils.logger import get_logger
from utils.constants import PERIOD_DAILY, ADJUST_QFQ

logger = get_logger(__name__)


class HistoryWorker(QThread):
    """历史行情获取线程"""
    
    data_ready = pyqtSignal(pd.DataFrame)
    error_occurred = pyqtSignal(str)
    finished_signal = pyqtSignal()
    
    def __init__(
        self,
        symbol: str,
        period: str = PERIOD_DAILY,
        start_date: str = None,
        end_date: str = None,
        adjust: str = ADJUST_QFQ
    ):
        super().__init__()
        self.symbol = symbol
        self.period = period
        self.start_date = start_date
        self.end_date = end_date
        self.adjust = adjust
        self.service = HistoryService()
    
    def run(self):
        try:
            df = self.service.get_history(
                symbol=self.symbol,
                period=self.period,
                start_date=self.start_date,
                end_date=self.end_date,
                adjust=self.adjust
            )
            self.data_ready.emit(df)
            self.finished_signal.emit()
        except Exception as e:
            logger.error(f"HistoryWorker 错误：{e}")
            self.error_occurred.emit(str(e))
            self.finished_signal.emit()
