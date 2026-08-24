"""
全局配置管理
支持 YAML 配置文件和运行时设置
"""
import os
import yaml
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, Dict, Any


@dataclass
class AIConfig:
    """AI 模型配置"""
    provider: str = "openai"  # openai, deepseek, qwen, ollama
    api_key: str = ""
    api_base: str = "https://api.openai.com/v1"
    model: str = "gpt-4o-mini"
    temperature: float = 0.2
    max_tokens: int = 2000
    timeout: int = 30
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AIConfig':
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class DatabaseConfig:
    """数据库配置"""
    db_path: str = ""
    echo: bool = False
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DatabaseConfig':
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class DataUpdateConfig:
    """数据更新配置"""
    auto_update: bool = True
    update_interval: int = 300  # 秒
    max_retry: int = 3
    timeout: int = 60
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DataUpdateConfig':
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class Settings:
    """全局设置"""
    app_name: str = "A 股智能量化分析终端"
    version: str = "1.0.0"
    
    # 路径配置
    base_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent)
    data_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent / "data")
    db_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent / "data" / "db")
    log_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent / "logs")
    
    # 子配置
    ai: AIConfig = field(default_factory=AIConfig)
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    data_update: DataUpdateConfig = field(default_factory=DataUpdateConfig)
    
    # 默认评分权重
    scoring_weights: Dict[str, float] = field(default_factory=lambda: {
        'fundamental': 0.30,  # 基本面
        'trend': 0.25,        # 技术趋势
        'valuation': 0.20,    # 估值
        'industry': 0.15,     # 行业景气
        'chip': 0.10          # 股东筹码
    })
    
    # AKShare 配置
    akshare_timeout: int = 30
    
    # 刷新间隔
    refresh_interval: int = 60
    
    # 日志配置
    log_level: str = 'INFO'
    log_format: str = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # 市场代码映射
    market_map: Dict[str, str] = field(default_factory=lambda: {
        'sh': '沪 A',
        'sz': '深 A',
        'bj': '北交所',
    })
    
    # 默认筛选条件
    default_filters: Dict[str, float] = field(default_factory=lambda: {
        'price_min': 0,
        'price_max': 10000,
        'pct_chg_min': -10,
        'pct_chg_max': 10,
        'market_cap_min': 0,
        'market_cap_max': 100000,
        'pe_min': 0,
        'pe_max': 1000,
        'turnover_min': 0,
        'turnover_max': 100,
    })
    
    def __post_init__(self):
        """初始化后处理"""
        # 确保目录存在
        self.data_dir.mkdir(exist_ok=True)
        self.db_dir.mkdir(exist_ok=True)
        self.log_dir.mkdir(exist_ok=True)
        
        # 设置默认数据库路径
        if not self.database.db_path:
            self.database.db_path = str(self.db_dir / "a_stock.db")
    
    @classmethod
    def load_from_yaml(cls, yaml_path: Optional[str] = None) -> 'Settings':
        """从 YAML 文件加载配置"""
        if yaml_path is None:
            yaml_path = Path(__file__).parent / "settings.yaml"
        
        settings = cls()
        
        if Path(yaml_path).exists():
            with open(yaml_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f) or {}
            
            if 'ai' in data:
                settings.ai = AIConfig.from_dict(data['ai'])
            if 'database' in data:
                settings.database = DatabaseConfig.from_dict(data['database'])
            if 'data_update' in data:
                settings.data_update = DataUpdateConfig.from_dict(data['data_update'])
            if 'scoring_weights' in data:
                settings.scoring_weights = data['scoring_weights']
            if 'akshare_timeout' in data:
                settings.akshare_timeout = data['akshare_timeout']
            if 'refresh_interval' in data:
                settings.refresh_interval = data['refresh_interval']
        
        return settings
    
    def save_to_yaml(self, yaml_path: Optional[str] = None):
        """保存配置到 YAML 文件"""
        if yaml_path is None:
            yaml_path = Path(__file__).parent / "settings.yaml"
        
        data = {
            'ai': {
                'provider': self.ai.provider,
                'api_key': self.ai.api_key,
                'api_base': self.ai.api_base,
                'model': self.ai.model,
                'temperature': self.ai.temperature,
                'max_tokens': self.ai.max_tokens,
                'timeout': self.ai.timeout,
            },
            'database': {
                'db_path': self.database.db_path,
                'echo': self.database.echo,
            },
            'data_update': {
                'auto_update': self.data_update.auto_update,
                'update_interval': self.data_update.update_interval,
                'max_retry': self.data_update.max_retry,
                'timeout': self.data_update.timeout,
            },
            'scoring_weights': self.scoring_weights,
            'akshare_timeout': self.akshare_timeout,
            'refresh_interval': self.refresh_interval,
        }
        
        with open(yaml_path, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, allow_unicode=True, default_flow_style=False)


# 全局单例
settings = Settings.load_from_yaml()

