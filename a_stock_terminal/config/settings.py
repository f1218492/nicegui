"""
A 股智能量化分析终端 - 全局配置管理
"""
import os
import yaml
from pathlib import Path
from typing import Any, Dict, Optional

class Settings:
    """全局配置管理类"""
    
    def __init__(self):
        self._config: Dict[str, Any] = {}
        self._config_file = Path(__file__).parent / "settings.yaml"
        self.load()
    
    def load(self) -> None:
        """加载配置文件"""
        if self._config_file.exists():
            with open(self._config_file, 'r', encoding='utf-8') as f:
                self._config = yaml.safe_load(f) or {}
        else:
            self._config = self._default_config()
            self.save()
    
    def save(self) -> None:
        """保存配置文件"""
        with open(self._config_file, 'w', encoding='utf-8') as f:
            yaml.dump(self._config, f, allow_unicode=True, default_flow_style=False)
    
    def _default_config(self) -> Dict[str, Any]:
        """默认配置"""
        return {
            "database": {
                "path": str(Path(__file__).parent.parent / "data" / "a_stock.db"),
                "echo": False
            },
            "ai": {
                "provider": "openai",
                "api_key": "",
                "base_url": "https://api.openai.com/v1",
                "model": "gpt-3.5-turbo",
                "temperature": 0.2,
                "timeout": 60
            },
            "data": {
                "cache_days": 7,
                "auto_update": True,
                "update_time": "17:30"
            },
            "ui": {
                "theme": "light",
                "font_size": 12,
                "refresh_interval": 300
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key: str, value: Any) -> None:
        """设置配置值"""
        keys = key.split('.')
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        self.save()
    
    @property
    def db_path(self) -> str:
        return self.get('database.path', 'a_stock.db')
    
    @property
    def ai_provider(self) -> str:
        return self.get('ai.provider', 'openai')
    
    @property
    def ai_api_key(self) -> str:
        return self.get('ai.api_key', '')
    
    @property
    def ai_base_url(self) -> str:
        return self.get('ai.base_url', 'https://api.openai.com/v1')
    
    @property
    def ai_model(self) -> str:
        return self.get('ai.model', 'gpt-3.5-turbo')


# 全局单例
settings = Settings()
