"""
数据库连接与管理模块
负责SQLite数据库的创建、连接和表结构管理
"""
import sqlite3
from pathlib import Path
from typing import Optional
import logging

from config.settings import DATABASE_PATH, LOG_FORMAT, LOG_LEVEL

# 配置日志
logging.basicConfig(level=LOG_LEVEL, format=LOG_FORMAT)
logger = logging.getLogger(__name__)


class Database:
    """数据库管理类，负责SQLite数据库的连接和表结构管理"""
    
    def __init__(self, db_path: Optional[Path] = None):
        """
        初始化数据库连接
        
        Args:
            db_path: 数据库文件路径，默认使用配置文件中的路径
        """
        self.db_path = db_path or DATABASE_PATH
        self._connection: Optional[sqlite3.Connection] = None
        
        # 确保data目录存在
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"数据库路径: {self.db_path}")
    
    @property
    def connection(self) -> sqlite3.Connection:
        """获取数据库连接，如果不存在则创建"""
        if self._connection is None:
            self._connection = sqlite3.connect(self.db_path)
            self._connection.row_factory = sqlite3.Row
            logger.info("数据库连接已建立")
        return self._connection
    
    def close(self):
        """关闭数据库连接"""
        if self._connection:
            self._connection.close()
            self._connection = None
            logger.info("数据库连接已关闭")
    
    def create_tables(self):
        """创建所有必要的表"""
        cursor = self.connection.cursor()
        
        # 创建股票基本信息表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_info (
                ts_code TEXT PRIMARY KEY,          -- 股票代码（格式：000001.SZ）
                symbol TEXT NOT NULL,               -- 纯数字代码
                name TEXT NOT NULL,                 -- 股票名称
                exchange TEXT NOT NULL,             -- 交易所（SH/SZ）
                list_date TEXT NOT NULL,            -- 上市日期（YYYYMMDD）
                delist_date TEXT,                   -- 退市日期（YYYYMMDD，未退则为空）
                is_st INTEGER DEFAULT 0,            -- 是否ST（1=是，0=否）
                is_suspended INTEGER DEFAULT 0,     -- 是否停牌（1=是，0=否）
                market TEXT,                        -- 所属板块（主板/创业板/科创板等）
                industry TEXT,                      -- 所属行业
                updated_at TEXT NOT NULL            -- 最后更新时间
            )
        """)
        
        # 创建日线行情表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_market (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts_code TEXT NOT NULL,              -- 股票代码
                trade_date TEXT NOT NULL,           -- 交易日期（YYYYMMDD）
                open REAL,                          -- 开盘价
                high REAL,                          -- 最高价
                low REAL,                           -- 最低价
                close REAL,                         -- 收盘价
                pre_close REAL,                     -- 昨收价
                change REAL,                        -- 涨跌额
                pct_chg REAL,                       -- 涨跌幅（%）
                volume REAL,                        -- 成交量（手）
                amount REAL,                        -- 成交额（千元）
                is_limit_up INTEGER DEFAULT 0,      -- 是否涨停（1=是，0=否）
                is_limit_down INTEGER DEFAULT 0,    -- 是否跌停（1=是，0=否）
                UNIQUE(ts_code, trade_date),        -- 唯一约束
                FOREIGN KEY (ts_code) REFERENCES stock_info(ts_code)
            )
        """)
        
        # 创建索引以提高查询性能
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_daily_market_ts_code 
            ON daily_market(ts_code)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_daily_market_trade_date 
            ON daily_market(trade_date)
        """)
        
        # 创建数据更新日志表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS data_update_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                table_name TEXT NOT NULL,
                update_type TEXT NOT NULL,          -- full/incremental
                records_count INTEGER,
                start_date TEXT,
                end_date TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        self.connection.commit()
        logger.info("数据库表结构创建完成")
    
    def execute_query(self, query: str, params: tuple = ()) -> list:
        """
        执行查询语句并返回结果
        
        Args:
            query: SQL查询语句
            params: 查询参数
            
        Returns:
            查询结果列表
        """
        cursor = self.connection.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()
    
    def execute_many(self, query: str, params_list: list):
        """
        批量执行插入/更新语句
        
        Args:
            query: SQL语句
            params_list: 参数列表
        """
        cursor = self.connection.cursor()
        cursor.executemany(query, params_list)
        self.connection.commit()
    
    def __enter__(self):
        """上下文管理器入口"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.close()


if __name__ == "__main__":
    # 测试数据库创建
    with Database() as db:
        db.create_tables()
        print("数据库初始化成功！")
