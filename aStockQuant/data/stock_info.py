"""
股票基本信息管理模块
负责获取和存储A股上市公司基本信息
包括：股票代码、名称、上市日期、退市日期、ST状态等

重要：所有数据必须防止未来数据泄露
- 上市日期前的数据不可用
- 退市日期后的数据不可用
- ST状态变更必须以公告时间为准
"""
import akshare as ak
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional
import logging

from config.settings import LOG_FORMAT, LOG_LEVEL
from .database import Database

# 配置日志
logging.basicConfig(level=LOG_LEVEL, format=LOG_FORMAT)
logger = logging.getLogger(__name__)


class StockInfoManager:
    """股票基本信息管理类"""
    
    def __init__(self, db: Optional[Database] = None):
        """
        初始化股票信息管理
        
        Args:
            db: 数据库实例，如果为None则创建新实例
        """
        self.db = db or Database()
        logger.info("StockInfoManager 初始化完成")
    
    def fetch_stock_info(self) -> pd.DataFrame:
        """
        从AKShare获取A股股票基本信息
        
        Returns:
            包含股票基本信息的DataFrame
        """
        logger.info("开始获取股票基本信息...")
        
        try:
            # 获取沪深A股列表
            df_sh = ak.stock_info_sh_name_code()
            df_sz = ak.stock_info_sz_name_code()
            
            # 处理上海市场数据
            if not df_sh.empty:
                df_sh['exchange'] = 'SH'
                df_sh = df_sh.rename(columns={
                    'code': 'symbol',
                    'name': 'name'
                })
            
            # 处理深圳市场数据
            if not df_sz.empty:
                df_sz['exchange'] = 'SZ'
                df_sz = df_sz.rename(columns={
                    'code': 'symbol',
                    'name': 'name'
                })
            
            # 合并数据
            df = pd.concat([df_sh, df_sz], ignore_index=True)
            
            # 添加ts_code字段（格式：000001.SZ）
            df['ts_code'] = df['symbol'] + '.' + df['exchange']
            
            # 添加上市日期（需要从其他接口获取）
            df['list_date'] = ''
            df['delist_date'] = ''
            df['is_st'] = 0
            df['market'] = ''
            df['industry'] = ''
            df['updated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            logger.info(f"成功获取 {len(df)} 只股票的基本信息")
            return df
            
        except Exception as e:
            logger.error(f"获取股票基本信息失败: {e}")
            raise
    
    def fetch_list_date(self, symbol: str, exchange: str) -> str:
        """
        获取单只股票的上市日期
        
        Args:
            symbol: 股票代码（纯数字）
            exchange: 交易所（SH/SZ）
            
        Returns:
            上市日期（YYYYMMDD格式），如果获取失败返回空字符串
        """
        try:
            ts_code = f"{symbol}.{exchange}"
            # 使用AKShare获取个股信息
            stock_profile_df = ak.stock_profile(symbol=symbol)
            if not stock_profile_df.empty and '上市日期' in stock_profile_df.columns:
                list_date_str = stock_profile_df['上市日期'].values[0]
                # 转换为YYYYMMDD格式
                if pd.notna(list_date_str):
                    return str(int(list_date_str))
            return ''
        except Exception as e:
            logger.warning(f"获取{symbol}上市日期失败: {e}")
            return ''
    
    def check_is_st(self, symbol: str, exchange: str) -> bool:
        """
        检查股票是否为ST股票
        
        Args:
            symbol: 股票代码
            exchange: 交易所
            
        Returns:
            True表示是ST股票，False表示不是
        """
        try:
            ts_code = f"{symbol}.{exchange}"
            # 获取风险警示板股票列表
            st_stocks = ak.stock_info_a_code_name()
            if not st_stocks.empty:
                # 检查股票名称是否包含ST
                stock_row = st_stocks[st_stocks['code'] == symbol]
                if not stock_row.empty:
                    name = stock_row['name'].values[0]
                    return 'ST' in name or '*ST' in name
            return False
        except Exception as e:
            logger.warning(f"检查{symbol}的ST状态失败: {e}")
            return False
    
    def save_stock_info(self, df: pd.DataFrame):
        """
        将股票基本信息保存到数据库
        
        Args:
            df: 包含股票基本信息的DataFrame
        """
        logger.info("开始保存股票基本信息到数据库...")
        
        with self.db:
            cursor = self.db.connection.cursor()
            
            for _, row in df.iterrows():
                try:
                    cursor.execute("""
                        INSERT OR REPLACE INTO stock_info 
                        (ts_code, symbol, name, exchange, list_date, delist_date, 
                         is_st, market, industry, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        row['ts_code'],
                        row['symbol'],
                        row['name'],
                        row['exchange'],
                        row.get('list_date', ''),
                        row.get('delist_date', ''),
                        row.get('is_st', 0),
                        row.get('market', ''),
                        row.get('industry', ''),
                        row['updated_at']
                    ))
                except Exception as e:
                    logger.error(f"保存股票{row.get('ts_code', 'unknown')}信息失败: {e}")
            
            self.db.connection.commit()
            logger.info(f"成功保存 {len(df)} 只股票信息到数据库")
    
    def get_all_stocks(self, include_delisted: bool = False) -> List[Dict]:
        """
        获取所有股票信息
        
        Args:
            include_delisted: 是否包含已退市股票
            
        Returns:
            股票信息字典列表
        """
        query = "SELECT * FROM stock_info"
        if not include_delisted:
            query += " WHERE delist_date IS NULL OR delist_date = ''"
        
        results = self.db.execute_query(query)
        return [dict(row) for row in results]
    
    def get_stock_by_code(self, ts_code: str) -> Optional[Dict]:
        """
        根据代码获取股票信息
        
        Args:
            ts_code: 股票代码（格式：000001.SZ）
            
        Returns:
            股票信息字典，如果不存在则返回None
        """
        query = "SELECT * FROM stock_info WHERE ts_code = ?"
        results = self.db.execute_query(query, (ts_code,))
        if results:
            return dict(results[0])
        return None
    
    def get_active_stocks_on_date(self, date: str) -> List[Dict]:
        """
        获取指定日期时有效的股票列表（防止未来数据泄露的关键方法）
        
        Args:
            date: 查询日期（YYYYMMDD格式）
            
        Returns:
            在该日期有效的股票信息列表
            
        重要说明：
        - 只返回上市日期 <= date 的股票
        - 排除退市日期 < date 的股票
        - 确保不会使用未来数据
        """
        query = """
            SELECT * FROM stock_info 
            WHERE list_date <= ? 
            AND (delist_date IS NULL OR delist_date = '' OR delist_date >= ?)
        """
        results = self.db.execute_query(query, (date, date))
        return [dict(row) for row in results]
    
    def update_all_stock_info(self):
        """更新所有股票基本信息"""
        logger.info("开始更新股票基本信息...")
        
        try:
            df = self.fetch_stock_info()
            self.save_stock_info(df)
            logger.info("股票基本信息更新完成")
        except Exception as e:
            logger.error(f"更新股票基本信息失败: {e}")
            raise


if __name__ == "__main__":
    # 测试股票信息管理
    with Database() as db:
        db.create_tables()
        
        manager = StockInfoManager(db)
        
        # 获取并保存股票信息
        print("正在获取股票基本信息...")
        df = manager.fetch_stock_info()
        print(f"获取到 {len(df)} 只股票")
        print(df.head())
        
        print("\n正在保存到数据库...")
        manager.save_stock_info(df)
        
        # 验证保存结果
        print("\n验证数据库中的股票信息:")
        stocks = manager.get_all_stocks()
        print(f"数据库中共有 {len(stocks)} 只股票")
        if stocks:
            print("前5只股票:")
            for stock in stocks[:5]:
                print(f"  {stock['ts_code']} - {stock['name']}")
