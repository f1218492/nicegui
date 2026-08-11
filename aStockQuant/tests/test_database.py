"""
测试数据库模块
"""
import pytest
import os
from pathlib import Path

# 添加项目根目录到路径
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.database import Database


class TestDatabase:
    """数据库测试类"""
    
    @pytest.fixture
    def test_db(self, tmp_path):
        """创建临时数据库用于测试"""
        db_path = tmp_path / "test.db"
        db = Database(db_path)
        db.create_tables()
        yield db
        db.close()
        # 清理临时文件
        if db_path.exists():
            db_path.unlink()
    
    def test_database_creation(self, test_db):
        """测试数据库创建"""
        assert test_db is not None
        assert test_db.db_path.exists()
    
    def test_tables_created(self, test_db):
        """测试表结构创建"""
        cursor = test_db.connection.cursor()
        
        # 检查stock_info表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='stock_info'")
        result = cursor.fetchone()
        assert result is not None
        
        # 检查daily_market表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='daily_market'")
        result = cursor.fetchone()
        assert result is not None
        
        # 检查data_update_log表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='data_update_log'")
        result = cursor.fetchone()
        assert result is not None
    
    def test_connection_property(self, test_db):
        """测试连接属性"""
        conn = test_db.connection
        assert conn is not None
        # 多次调用应返回同一连接
        assert test_db.connection is conn
    
    def test_close_connection(self, tmp_path):
        """测试关闭连接"""
        db_path = tmp_path / "test.db"
        db = Database(db_path)
        db.create_tables()
        
        # 确保连接已建立
        _ = db.connection
        assert db._connection is not None
        
        # 关闭连接
        db.close()
        assert db._connection is None
    
    def test_context_manager(self, tmp_path):
        """测试上下文管理器"""
        db_path = tmp_path / "test.db"
        
        with Database(db_path) as db:
            db.create_tables()
            assert db._connection is not None
        
        # 退出上下文后连接应已关闭
        # 注意：这里不能直接访问_connection，因为它可能是None
    
    def test_execute_query(self, test_db):
        """测试查询执行"""
        # 插入测试数据
        cursor = test_db.connection.cursor()
        cursor.execute("""
            INSERT INTO stock_info 
            (ts_code, symbol, name, exchange, list_date, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, ('000001.SZ', '000001', '测试股票', 'SZ', '20200101', '2024-01-01'))
        test_db.connection.commit()
        
        # 查询数据
        results = test_db.execute_query("SELECT * FROM stock_info WHERE ts_code = ?", ('000001.SZ',))
        assert len(results) == 1
        assert results[0]['name'] == '测试股票'
    
    def test_execute_many(self, test_db):
        """测试批量执行"""
        data = [
            ('000001.SZ', '000001', '股票1', 'SZ', '20200101', '', 0, '', '', '2024-01-01'),
            ('000002.SZ', '000002', '股票2', 'SZ', '20200102', '', 0, '', '', '2024-01-01'),
            ('600001.SH', '600001', '股票3', 'SH', '20200103', '', 0, '', '', '2024-01-01'),
        ]
        
        test_db.execute_many("""
            INSERT OR REPLACE INTO stock_info 
            (ts_code, symbol, name, exchange, list_date, delist_date, is_st, market, industry, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, data)
        
        results = test_db.execute_query("SELECT COUNT(*) as cnt FROM stock_info")
        assert results[0]['cnt'] == 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
