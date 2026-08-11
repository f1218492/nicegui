"""
日线行情数据获取与存储模块
负责从AKShare获取A股日线行情数据并存储到SQLite数据库

重要：严格防止未来数据泄露
- 只能获取历史已发生的行情数据
- 不能使用前复权/后复权数据（避免使用未来分红信息）
- 涨跌停判断必须基于当日实际数据
"""
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging
import time

from config.settings import LOG_FORMAT, LOG_LEVEL
from .database import Database

# 配置日志
logging.basicConfig(level=LOG_LEVEL, format=LOG_FORMAT)
logger = logging.getLogger(__name__)


class MarketDataManager:
    """日线行情数据管理类"""
    
    def __init__(self, db: Optional[Database] = None):
        """
        初始化行情数据管理
        
        Args:
            db: 数据库实例，如果为None则创建新实例
        """
        self.db = db or Database()
        logger.info("MarketDataManager 初始化完成")
    
    def fetch_daily_market(self, ts_code: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        获取单只股票的日线行情数据
        
        Args:
            ts_code: 股票代码（格式：000001.SZ）
            start_date: 开始日期（YYYYMMDD）
            end_date: 结束日期（YYYYMMDD）
            
        Returns:
            包含日线行情的DataFrame
            
        重要说明：
        - 使用不复权数据，避免未来数据泄露
        - 返回的数据包含OHLCV、涨跌幅、成交量等
        """
        try:
            symbol = ts_code.split('.')[0]
            exchange = ts_code.split('.')[1].lower()
            
            # 使用AKShare获取日线数据
            df = ak.stock_zh_a_hist(
                symbol=symbol,
                period="daily",
                start_date=start_date,
                end_date=end_date,
                adjust=""  # 不复权，防止未来数据泄露
            )
            
            if df.empty:
                logger.warning(f"{ts_code} 在 {start_date}-{end_date} 期间无数据")
                return pd.DataFrame()
            
            # 标准化列名
            df = df.rename(columns={
                '日期': 'trade_date',
                '开盘': 'open',
                '最高': 'high',
                '最低': 'low',
                '收盘': 'close',
                '成交量': 'volume',
                '成交额': 'amount',
                '振幅': 'amplitude',
                '涨跌幅': 'pct_chg',
                '涨跌额': 'change',
                '换手率': 'turnover'
            })
            
            # 添加ts_code
            df['ts_code'] = ts_code
            
            # 转换日期格式为YYYYMMDD
            df['trade_date'] = pd.to_datetime(df['trade_date']).dt.strftime('%Y%m%d')
            
            # 计算昨收价
            df['pre_close'] = df['close'].shift(1)
            
            # 判断涨跌停（简化版，精确版需要结合前一日收盘价和涨跌幅限制）
            df['is_limit_up'] = (df['pct_chg'] >= 9.8).astype(int)
            df['is_limit_down'] = (df['pct_chg'] <= -9.8).astype(int)
            
            # 选择需要的列
            columns = ['ts_code', 'trade_date', 'open', 'high', 'low', 'close', 
                      'pre_close', 'change', 'pct_chg', 'volume', 'amount',
                      'is_limit_up', 'is_limit_down']
            
            df = df[columns]
            
            logger.info(f"成功获取 {ts_code} 的行情数据，共 {len(df)} 条")
            return df
            
        except Exception as e:
            logger.error(f"获取{ts_code}行情数据失败: {e}")
            return pd.DataFrame()
    
    def save_daily_market(self, df: pd.DataFrame):
        """
        将日线行情数据保存到数据库
        
        Args:
            df: 包含日线行情的DataFrame
        """
        if df.empty:
            logger.warning("没有数据需要保存")
            return
        
        logger.info(f"开始保存 {len(df)} 条行情数据到数据库...")
        
        with self.db:
            cursor = self.db.connection.cursor()
            
            for _, row in df.iterrows():
                try:
                    cursor.execute("""
                        INSERT OR REPLACE INTO daily_market 
                        (ts_code, trade_date, open, high, low, close, pre_close,
                         change, pct_chg, volume, amount, is_limit_up, is_limit_down)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        row['ts_code'],
                        row['trade_date'],
                        float(row['open']) if pd.notna(row['open']) else None,
                        float(row['high']) if pd.notna(row['high']) else None,
                        float(row['low']) if pd.notna(row['low']) else None,
                        float(row['close']) if pd.notna(row['close']) else None,
                        float(row['pre_close']) if pd.notna(row['pre_close']) else None,
                        float(row['change']) if pd.notna(row['change']) else None,
                        float(row['pct_chg']) if pd.notna(row['pct_chg']) else None,
                        float(row['volume']) if pd.notna(row['volume']) else None,
                        float(row['amount']) if pd.notna(row['amount']) else None,
                        int(row['is_limit_up']),
                        int(row['is_limit_down'])
                    ))
                except Exception as e:
                    logger.error(f"保存{row['ts_code']}在{row['trade_date']}的数据失败: {e}")
            
            self.db.connection.commit()
            
            # 记录更新日志
            cursor.execute("""
                INSERT INTO data_update_log 
                (table_name, update_type, records_count, start_date, end_date)
                VALUES (?, ?, ?, ?, ?)
            """, ('daily_market', 'incremental', len(df), 
                  df['trade_date'].min(), df['trade_date'].max()))
            self.db.connection.commit()
            
            logger.info(f"成功保存 {len(df)} 条行情数据")
    
    def get_market_data(self, ts_code: str, start_date: str, end_date: str) -> List[Dict]:
        """
        从数据库获取指定股票在指定时间段的行情数据
        
        Args:
            ts_code: 股票代码
            start_date: 开始日期（YYYYMMDD）
            end_date: 结束日期（YYYYMMDD）
            
        Returns:
            行情数据字典列表
        """
        query = """
            SELECT * FROM daily_market 
            WHERE ts_code = ? AND trade_date BETWEEN ? AND ?
            ORDER BY trade_date
        """
        results = self.db.execute_query(query, (ts_code, start_date, end_date))
        return [dict(row) for row in results]
    
    def get_market_data_on_date(self, date: str) -> pd.DataFrame:
        """
        获取指定交易日所有股票的行情数据
        
        Args:
            date: 交易日期（YYYYMMDD）
            
        Returns:
            包含所有股票当日行情的DataFrame
            
        重要说明：
        - 此方法用于回测时获取某一日的市场数据
        - 确保只返回该日及之前的数据，防止未来数据泄露
        """
        query = """
            SELECT * FROM daily_market 
            WHERE trade_date = ?
        """
        results = self.db.execute_query(query, (date,))
        
        if not results:
            return pd.DataFrame()
        
        df = pd.DataFrame([dict(row) for row in results])
        return df
    
    def get_latest_trade_date(self, ts_code: str) -> Optional[str]:
        """
        获取某只股票最新的交易日期
        
        Args:
            ts_code: 股票代码
            
        Returns:
            最新交易日期（YYYYMMDD），如果没有数据则返回None
        """
        query = """
            SELECT MAX(trade_date) as latest_date 
            FROM daily_market 
            WHERE ts_code = ?
        """
        results = self.db.execute_query(query, (ts_code,))
        if results and results[0]['latest_date']:
            return results[0]['latest_date']
        return None
    
    def download_all_stocks_market_data(self, start_date: str, end_date: str, 
                                        delay_seconds: float = 0.5):
        """
        批量下载所有股票的日线行情数据
        
        Args:
            start_date: 开始日期（YYYYMMDD）
            end_date: 结束日期（YYYYMMDD）
            delay_seconds: 请求间隔时间（秒），避免触发API限流
            
        重要说明：
        - 此方法会遍历数据库中所有股票
        - 建议分批执行，避免一次性请求过多数据
        """
        from .stock_info import StockInfoManager
        
        stock_manager = StockInfoManager(self.db)
        stocks = stock_manager.get_all_stocks()
        
        logger.info(f"开始下载 {len(stocks)} 只股票的行情数据...")
        
        success_count = 0
        fail_count = 0
        
        for i, stock in enumerate(stocks):
            ts_code = stock['ts_code']
            
            # 检查是否已有部分数据
            latest_date = self.get_latest_trade_date(ts_code)
            actual_start = start_date
            if latest_date:
                # 增量更新：只下载最新日期之后的数据
                next_day = (datetime.strptime(latest_date, '%Y%m%d') + timedelta(days=1)).strftime('%Y%m%d')
                if next_day > end_date:
                    logger.info(f"{ts_code} 数据已是最新，跳过")
                    continue
                actual_start = next_day
                logger.info(f"{ts_code} 增量更新：{actual_start} - {end_date}")
            
            try:
                df = self.fetch_daily_market(ts_code, actual_start, end_date)
                
                if not df.empty:
                    self.save_daily_market(df)
                    success_count += 1
                else:
                    fail_count += 1
                
                # 延迟请求，避免触发限流
                if i < len(stocks) - 1:
                    time.sleep(delay_seconds)
                    
            except Exception as e:
                logger.error(f"下载{ts_code}失败: {e}")
                fail_count += 1
            
            # 每100只股票打印进度
            if (i + 1) % 100 == 0:
                logger.info(f"进度：{i+1}/{len(stocks)}, 成功：{success_count}, 失败：{fail_count}")
        
        logger.info(f"下载完成！成功：{success_count}, 失败：{fail_count}")
    
    def check_data_integrity(self, ts_code: str, start_date: str, end_date: str) -> Dict:
        """
        检查某只股票在指定时间段的数据完整性
        
        Args:
            ts_code: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            检查结果字典
        """
        data = self.get_market_data(ts_code, start_date, end_date)
        
        if not data:
            return {
                'ts_code': ts_code,
                'has_data': False,
                'record_count': 0,
                'missing_dates': [],
                'issue': '无数据'
            }
        
        df = pd.DataFrame(data)
        
        # 检查是否有空值
        null_counts = df[['open', 'high', 'low', 'close', 'volume']].isnull().sum()
        
        # 生成交易日序列（简单版，实际需要排除节假日）
        expected_dates = pd.date_range(start=start_date, end=end_date, freq='B')
        expected_dates = expected_dates.strftime('%Y%m%d').tolist()
        actual_dates = df['trade_date'].tolist()
        missing_dates = set(expected_dates) - set(actual_dates)
        
        return {
            'ts_code': ts_code,
            'has_data': True,
            'record_count': len(df),
            'date_range': f"{df['trade_date'].min()} - {df['trade_date'].max()}",
            'null_counts': null_counts.to_dict(),
            'missing_dates': list(missing_dates)[:10],  # 只显示前10个缺失日期
            'missing_count': len(missing_dates)
        }


if __name__ == "__main__":
    # 测试行情数据管理
    with Database() as db:
        db.create_tables()
        
        manager = MarketDataManager(db)
        
        # 测试获取单只股票数据
        test_stock = "000001.SZ"
        print(f"\n测试获取 {test_stock} 的行情数据...")
        
        end_date = datetime.now().strftime('%Y%m%d')
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y%m%d')
        
        df = manager.fetch_daily_market(test_stock, start_date, end_date)
        
        if not df.empty:
            print(f"\n获取到 {len(df)} 条数据:")
            print(df.head())
            print("\n最后5条数据:")
            print(df.tail())
            
            # 保存到数据库
            print("\n保存到数据库...")
            manager.save_daily_market(df)
            
            # 验证保存结果
            print("\n从数据库读取验证:")
            data = manager.get_market_data(test_stock, start_date, end_date)
            print(f"数据库中有 {len(data)} 条记录")
        else:
            print("未获取到数据")
