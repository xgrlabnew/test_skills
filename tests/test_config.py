"""
配置管理测试
"""

import pytest
import tempfile
from pathlib import Path
import os

from src.config import Config, AppConfig, SkillsConfig, AgentConfig


class TestConfig:
    """配置测试"""

    def test_default_config(self):
        """测试默认配置"""
        config = Config()

        assert config.app.name == "DeepSeek Skills Console"
        assert config.app.version == "2.0.0"
        assert config.agent.max_iterations == 10
        assert config.agent.temperature == 0.7

    def test_config_from_dict(self):
        """测试从字典创建配置"""
        data = {
            'app': {'name': 'Test App', 'version': '1.0.0', 'debug': True},
            'agent': {'max_iterations': 5, 'temperature': 0.5, 'max_tokens': 2048}
        }

        config = Config()
        config.app = AppConfig(**data['app'])
        config.agent = AgentConfig(**data['agent'])

        assert config.app.name == "Test App"
        assert config.agent.max_iterations == 5
        assert config.agent.temperature == 0.5

    def test_load_from_yaml(self):
        """测试从 YAML 文件加载配置"""
        # 创建临时配置文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("""
app:
  name: Test App
  version: 1.0.0
  debug: true

agent:
  max_iterations: 5
  temperature: 0.5
  max_tokens: 2048
""")
            temp_file = f.name

        try:
            # 设置环境变量
            os.environ['DEEPSEEK_API_KEY'] = 'test_key_123'

            config = Config.load(temp_file)

            assert config.app.name == "Test App"
            assert config.agent.max_iterations == 5
            assert config.deepseek_api_key == "test_key_123"

        finally:
            # 清理
            os.unlink(temp_file)
            del os.environ['DEEPSEEK_API_KEY']

    def test_config_validation(self):
        """测试配置验证"""
        config = Config()
        config.deepseek_api_key = "test_key"

        assert config.validate() is True

    def test_config_validation_missing_api_key(self):
        """测试配置验证 - 缺少 API Key"""
        config = Config()
        config.deepseek_api_key = ""

        assert config.validate() is False


class TestAppConfig:
    """应用配置测试"""

    def test_app_config_defaults(self):
        """测试应用配置默认值"""
        config = AppConfig()

        assert config.name == "DeepSeek Skills Console"
        assert config.version == "2.0.0"
        assert config.debug is False


class TestSkillsConfig:
    """技能配置测试"""

    def test_skills_config_defaults(self):
        """测试技能配置默认值"""
        config = SkillsConfig()

        assert config.auto_update is True
        assert config.update_interval == 86400
        assert config.skills_dir == "./skills"


class TestAgentConfig:
    """Agent 配置测试"""

    def test_agent_config_defaults(self):
        """测试 Agent 配置默认值"""
        config = AgentConfig()

        assert config.max_iterations == 10
        assert config.temperature == 0.7
        assert config.max_tokens == 4096
