#!/usr/bin/env python3
"""
A 股智能量化分析终端 - 主程序入口
"""
import sys
import asyncio
import logging
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from qasync import QAsyncioApplication

from config.settings import settings
from data.db.database import init_db
from ui.main_window import MainWindow


def setup_logging():
    """配置日志系统"""
    log_dir = Path(settings.log_dir)
    log_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=getattr(logging, settings.log_level),
        format=settings.log_format,
        handlers=[
            logging.FileHandler(log_dir / 'app.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info("A 股智能量化分析终端启动")
    return logger


async def main():
    """异步主函数"""
    # 初始化数据库
    init_db()
    
    # 创建应用
    app = QAsyncioApplication(sys.argv)
    app.setStyle('Fusion')
    
    # 设置默认字体
    from PyQt6.QtGui import QFont
    font = QFont('Microsoft YaHei', 9)
    app.setFont(font)
    
    # 创建主窗口
    window = MainWindow()
    window.show()
    
    # 运行事件循环
    await app.exec_()


if __name__ == '__main__':
    # 设置日志
    logger = setup_logging()
    
    try:
        # 运行异步主函数
        asyncio.run(main())
    except Exception as e:
        logger.exception(f"程序异常退出：{e}")
        sys.exit(1)
