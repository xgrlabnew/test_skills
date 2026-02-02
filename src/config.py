"""
配置管理模块

加载和管理应用配置
"""

import os
from pathlib import Path
from typing import Any, Dict
from dataclasses import dataclass, field
import yaml
from dotenv import load_dotenv


@dataclass
class AppConfig:
    """应用配置"""
    name: str = "DeepSeek Skills Console"
    version: str = "2.0.0"
    debug: bool = False


@dataclass
class SkillsConfig:
    """技能配置"""
    sources: list = field(default_factory=list)
    auto_update: bool = True
    update_interval: int = 86400
    skills_dir: str = "./skills"


@dataclass
class AgentConfig:
    """Agent 配置"""
    max_iterations: int = 10
    temperature: float = 0.7
    max_tokens: int = 4096


@dataclass
class SessionConfig:
    """会话配置"""
    max_history: int = 50
    timeout: int = 1800
    persist: bool = True
    sessions_dir: str = "./data/sessions"


@dataclass
class LoggingConfig:
    """日志配置"""
    level: str = "INFO"
    file: str = "./logs/app.log"
    rotation: str = "1 day"
    retention: str = "30 days"


@dataclass
class Config:
    """总配置"""
    app: AppConfig = field(default_factory=AppConfig)
    skills: SkillsConfig = field(default_factory=SkillsConfig)
    agent: AgentConfig = field(default_factory=AgentConfig)
    session: SessionConfig = field(default_factory=SessionConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)

    # 从环境变量加载的配置
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"

    @classmethod
    def load(cls, config_file: str = "./config.yaml") -> 'Config':
        """
        加载配置

        Args:
            config_file: 配置文件路径

        Returns:
            配置对象
        """
        # 加载 .env 文件
        load_dotenv()

        config = cls()

        # 加载 YAML 配置文件
        config_path = Path(config_file)
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)

            # 解析配置
            if 'app' in data:
                config.app = AppConfig(**data['app'])
            if 'skills' in data:
                config.skills = SkillsConfig(**data['skills'])
            if 'agent' in data:
                config.agent = AgentConfig(**data['agent'])
            if 'session' in data:
                config.session = SessionConfig(**data['session'])
            if 'logging' in data:
                config.logging = LoggingConfig(**data['logging'])

        # 从环境变量加载
        config.deepseek_api_key = os.getenv('DEEPSEEK_API_KEY', '')
        config.deepseek_base_url = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com')
        config.deepseek_model = os.getenv('DEEPSEEK_MODEL', 'deepseek-chat')

        # 验证必需的配置
        if not config.deepseek_api_key:
            raise ValueError(
                "DEEPSEEK_API_KEY is required! "
                "Please set it in .env file or environment variable."
            )

        return config

    def validate(self) -> bool:
        """
        验证配置

        Returns:
            是否有效
        """
        # 验证 API Key
        if not self.deepseek_api_key:
            print("Error: DEEPSEEK_API_KEY is not set")
            return False

        # 验证目录
        Path(self.skills.skills_dir).mkdir(parents=True, exist_ok=True)
        Path(self.session.sessions_dir).mkdir(parents=True, exist_ok=True)
        Path(self.logging.file).parent.mkdir(parents=True, exist_ok=True)

        return True


class ConfigManager:
    """配置管理器"""

    def __init__(self, config_file: str = "./config.yaml"):
        self.config_file = config_file
        self._config = None

    @property
    def config(self) -> Config:
        """获取配置（懒加载）"""
        if self._config is None:
            self._config = Config.load(self.config_file)
        return self._config

    def reload(self):
        """重新加载配置"""
        self._config = Config.load(self.config_file)

    def save(self, config: Config):
        """
        保存配置到文件

        Args:
            config: 配置对象
        """
        data = {
            'app': {
                'name': config.app.name,
                'version': config.app.version,
                'debug': config.app.debug
            },
            'skills': {
                'sources': config.skills.sources,
                'auto_update': config.skills.auto_update,
                'update_interval': config.skills.update_interval,
                'skills_dir': config.skills.skills_dir
            },
            'agent': {
                'max_iterations': config.agent.max_iterations,
                'temperature': config.agent.temperature,
                'max_tokens': config.agent.max_tokens
            },
            'session': {
                'max_history': config.session.max_history,
                'timeout': config.session.timeout,
                'persist': config.session.persist,
                'sessions_dir': config.session.sessions_dir
            },
            'logging': {
                'level': config.logging.level,
                'file': config.logging.file,
                'rotation': config.logging.rotation,
                'retention': config.logging.retention
            }
        }

        config_path = Path(self.config_file)
        config_path.parent.mkdir(parents=True, exist_ok=True)

        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
