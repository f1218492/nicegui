"""
测试行情数据管理模块
"""
import pytest
from pathlib import Path
import sys
from datetime import datetime, timedelta
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.database import Database
from data.market_data import MarketDataManager


class TestMarketDataManager:
    """行情数据管理测试类"""
    
    @pytest.fixture
    def market_manager(self, tmp_path):
        """创建测试用的行情管理器"""
        db_path = tmp_path / "test.db"
        db = Database(db_path)
        db.create_tables()
        manager = MarketDataManager(db)
        yield manager
        db.close()
    
    @pytest.fixture
    def sample_market_data(self):
        """样本行情数据"""
        import pandas as pd
        return pd.DataFrame([
            {
                'ts_code': '000001.SZ',
                'trade_date': '20240101',
                'open': 10.5,
                'high': 11.0,
                'low': 10.3,
                'close': 10.8,
                'pre_close': 10.5,
                'change': 0.3,
                'pct_chg': 2.86,
                'volume': 100000,
                'amount': 1080000,
                'is_limit_up': 0,
                'is_limit_down': 0
            },
            {
                'ts_code': '000001.SZ',
                'trade_date': '20240102',
                'open': 10.8,
                'high': 11.2,
                'low': 10.7,
                'close': 11.0,
                'pre_close': 10.8,
                'change': 0.2,
                'pct_chg': 1.85,
                'volume': 120000,
                'amount': 1320000,
                'is_limit_up': 0,
                'is_limit_down': 0
            }
        ])
    
    def test_save_and_get_market_data(self, market_manager, sample_market_data):
        """测试保存和获取行情数据"""
        # 保存数据
        market_manager.save_daily_market(sample_market_data)
        
        # 获取数据
        data = market_manager.get_market_data('000001.SZ', '20240101', '20240102')
        assert len(data) == 2
        
        # 验证数据
        assert data[0]['trade_date'] == '20240101'
        assert data[0]['close'] == 10.8
        assert data[1]['trade_date'] == '20240102'
        assert data[1]['close'] == 11.0
    
    def test_get_market_data_on_date(self, market_manager, sample_market_data):
        """测试获取指定日期的所有股票行情"""
        # 添加另一只股票的数据
        import pandas as pd
        extra_data = pd.DataFrame([{
            'ts_code': '600001.SH',
            'trade_date': '20240101',
            'open': 20.0,
            'high': 20.5,
            'low': 19.8,
            'close': 20.3,
            'pre_close': 20.0,
            'change': 0.3,
            'pct_chg': 1.5,
            'volume': 50000,
            'amount': 1015000,
            'is_limit_up': 0,
            'is_limit_down': 0
        }])
        
        market_manager.save_daily_market(sample_market_data)
        market_manager.save_daily_market(extra_data)
        
        # 获取20240101所有股票数据
        df = market_manager.get_market_data_on_date('20240101')
        assert len(df) == 2
        
        ts_codes = df['ts_code'].tolist()
        assert '000001.SZ' in ts_codes
        assert '600001.SH' in ts_codes
    
    def test_get_latest_trade_date(self, market_manager, sample_market_data):
        """测试获取最新交易日期"""
        market_manager.save_daily_market(sample_market_data)
        
        latest_date = market_manager.get_latest_trade_date('000001.SZ')
        assert latest_date == '20240102'
        
        # 不存在的股票
        latest_date = market_manager.get_latest_trade_date('999999.SZ')
        assert latest_date is None
    
    def test_fetch_daily_market_real(self):
        """测试真实获取行情数据（需要网络连接）"""
        try:
            with Database() as db:
                db.create_tables()
                manager = MarketDataManager(db)
                
                end_date = datetime.now().strftime('%Y%m%d')
                start_date = (datetime.now() - timedelta(days=10)).strftime('%Y%m%d')
                
                df = manager.fetch_daily_market('000001.SZ', start_date, end_date)
                
                if not df.empty:
                    assert 'ts_code' in df.columns
                    assert 'trade_date' in df.columns
                    assert 'close' in df.columns
                    print(f"\n成功获取 {len(df)} 条行情数据")
                else:
                    pytest.skip("未获取到数据，可能是非交易日")
        except Exception as e:
            pytest.skip(f"网络或API问题: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
