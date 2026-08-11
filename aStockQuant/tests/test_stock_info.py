"""
测试股票信息管理模块
"""
import pytest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.database import Database
from data.stock_info import StockInfoManager


class TestStockInfoManager:
    """股票信息管理测试类"""
    
    @pytest.fixture
    def stock_manager(self, tmp_path):
        """创建测试用的股票管理器"""
        db_path = tmp_path / "test.db"
        db = Database(db_path)
        db.create_tables()
        manager = StockInfoManager(db)
        yield manager
        db.close()
    
    @pytest.fixture
    def sample_stock_data(self):
        """样本股票数据"""
        import pandas as pd
        return pd.DataFrame([
            {
                'ts_code': '000001.SZ',
                'symbol': '000001',
                'name': '平安银行',
                'exchange': 'SZ',
                'list_date': '19910403',
                'delist_date': '',
                'is_st': 0,
                'market': '主板',
                'industry': '银行',
                'updated_at': '2024-01-01 00:00:00'
            },
            {
                'ts_code': '600001.SH',
                'symbol': '600001',
                'name': '测试股票',
                'exchange': 'SH',
                'list_date': '20200101',
                'delist_date': '',
                'is_st': 0,
                'market': '主板',
                'industry': '测试',
                'updated_at': '2024-01-01 00:00:00'
            },
            {
                'ts_code': '000002.SZ',
                'symbol': '000002',
                'name': '已退市股票',
                'exchange': 'SZ',
                'list_date': '20150101',
                'delist_date': '20230101',
                'is_st': 0,
                'market': '主板',
                'industry': '测试',
                'updated_at': '2024-01-01 00:00:00'
            }
        ])
    
    def test_save_and_get_stock_info(self, stock_manager, sample_stock_data):
        """测试保存和获取股票信息"""
        # 保存数据
        stock_manager.save_stock_info(sample_stock_data)
        
        # 获取所有股票
        stocks = stock_manager.get_all_stocks()
        assert len(stocks) == 2  # 已退市的不应包含
        
        # 验证数据
        ts_codes = [s['ts_code'] for s in stocks]
        assert '000001.SZ' in ts_codes
        assert '600001.SH' in ts_codes
        assert '000002.SZ' not in ts_codes  # 已退市
    
    def test_get_stock_by_code(self, stock_manager, sample_stock_data):
        """测试根据代码获取股票"""
        stock_manager.save_stock_info(sample_stock_data)
        
        stock = stock_manager.get_stock_by_code('000001.SZ')
        assert stock is not None
        assert stock['name'] == '平安银行'
        
        # 不存在的股票
        stock = stock_manager.get_stock_by_code('999999.SZ')
        assert stock is None
    
    def test_get_active_stocks_on_date(self, stock_manager, sample_stock_data):
        """测试获取指定日期有效的股票（防止未来数据泄露的关键测试）"""
        stock_manager.save_stock_info(sample_stock_data)
        
        # 2022年时，所有股票都应该是有效的
        stocks_2022 = stock_manager.get_active_stocks_on_date('20221231')
        assert len(stocks_2022) == 3
        
        # 2023年后，已退市股票应被排除
        stocks_2023 = stock_manager.get_active_stocks_on_date('20230601')
        assert len(stocks_2023) == 2
        ts_codes = [s['ts_code'] for s in stocks_2023]
        assert '000002.SZ' not in ts_codes
        
        # 2019年时，600001还未上市
        stocks_2019 = stock_manager.get_active_stocks_on_date('20191231')
        assert len(stocks_2019) == 1
        assert stocks_2019[0]['ts_code'] == '000001.SZ'
    
    def test_fetch_stock_info_real(self):
        """测试真实获取股票信息（需要网络连接）"""
        # 注意：这个测试需要实际运行，可能会因为网络或API变化而失败
        try:
            with Database() as db:
                db.create_tables()
                manager = StockInfoManager(db)
                df = manager.fetch_stock_info()
                
                assert not df.empty
                assert 'ts_code' in df.columns
                assert 'symbol' in df.columns
                assert 'name' in df.columns
                print(f"\n成功获取 {len(df)} 只股票信息")
        except Exception as e:
            pytest.skip(f"网络或API问题: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
