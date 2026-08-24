"""
板块服务层（行业/概念）
"""
import pandas as pd
from typing import Dict, List
from data.akshare_client import AKShareClient
from data.models import init_db, IndustryBoard, ConceptBoard
from datetime import datetime
from utils.logger import get_logger

logger = get_logger(__name__)


class BoardService:
    """板块服务"""
    
    def __init__(self):
        self.client = AKShareClient()
        self.db_session = init_db()
    
    # ==================== 行业板块 ====================
    
    def get_industry_list(self) -> pd.DataFrame:
        """获取行业板块列表"""
        return self.client.get_industry_list()
    
    def get_industry_cons(self, industry_name: str) -> pd.DataFrame:
        """获取行业成分股"""
        return self.client.get_industry_cons(industry_name)
    
    def get_industry_history(self, industry_name: str, period: str = 'daily') -> pd.DataFrame:
        """获取行业历史行情"""
        return self.client.get_industry_history(industry_name, period)
    
    def save_industry_to_db(self, df: pd.DataFrame):
        """保存行业板块到数据库"""
        try:
            if df.empty:
                return
            
            for _, row in df.iterrows():
                industry = self.db_session.query(IndustryBoard).filter_by(name=row.get('板块名称', '')).first()
                if not industry:
                    industry = IndustryBoard(name=row.get('板块名称', ''))
                
                industry.pct_chg = row.get('涨跌幅', 0)
                industry.amount = row.get('成交额', 0)
                industry.rise_count = row.get('上涨家数', 0)
                industry.fall_count = row.get('下跌家数', 0)
                industry.updated_at = datetime.now()
                
                if industry.id is None:
                    self.db_session.add(industry)
            
            self.db_session.commit()
            logger.info(f"保存 {len(df)} 个行业板块到数据库")
        except Exception as e:
            logger.error(f"保存行业板块到数据库失败：{e}")
            self.db_session.rollback()
    
    # ==================== 概念板块 ====================
    
    def get_concept_list(self) -> pd.DataFrame:
        """获取概念板块列表"""
        return self.client.get_concept_list()
    
    def get_concept_cons(self, concept_name: str) -> pd.DataFrame:
        """获取概念成分股"""
        return self.client.get_concept_cons(concept_name)
    
    def get_concept_history(self, concept_name: str, period: str = 'daily') -> pd.DataFrame:
        """获取概念历史行情"""
        return self.client.get_concept_history(concept_name, period)
    
    def save_concept_to_db(self, df: pd.DataFrame):
        """保存概念板块到数据库"""
        try:
            if df.empty:
                return
            
            for _, row in df.iterrows():
                concept = self.db_session.query(ConceptBoard).filter_by(name=row.get('板块名称', '')).first()
                if not concept:
                    concept = ConceptBoard(name=row.get('板块名称', ''))
                
                concept.pct_chg = row.get('涨跌幅', 0)
                concept.amount = row.get('成交额', 0)
                concept.rise_count = row.get('上涨家数', 0)
                concept.fall_count = row.get('下跌家数', 0)
                concept.updated_at = datetime.now()
                
                if concept.id is None:
                    self.db_session.add(concept)
            
            self.db_session.commit()
            logger.info(f"保存 {len(df)} 个概念板块到数据库")
        except Exception as e:
            logger.error(f"保存概念板块到数据库失败：{e}")
            self.db_session.rollback()
