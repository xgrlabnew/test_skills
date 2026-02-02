"""
核心模块测试
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, MagicMock

from src.core.agent_loop import AgentLoop, SessionContext
from src.core.prompt_builder import PromptBuilder
from src.llm.deepseek import DeepSeekClient
from src.skills_engine.registry import SkillRegistry, SkillMetadata


@pytest.fixture
def mock_deepseek_client():
    """Mock DeepSeek 客户端"""
    client = Mock(spec=DeepSeekClient)
    return client


@pytest.fixture
def mock_skill_registry():
    """Mock 技能注册表"""
    registry = Mock(spec=SkillRegistry)

    # 添加测试技能
    test_skill = SkillMetadata(
        name="test-skill",
        description="测试技能",
        usage_hint="测试时使用",
        category="测试",
        local_path="/tmp/test",
        skill_file="/tmp/test/SKILL.md"
    )

    registry.list_all.return_value = [test_skill]
    registry.load.return_value = "# Test Skill\n\nThis is a test skill."

    return registry


@pytest.fixture
def agent_loop(mock_deepseek_client, mock_skill_registry):
    """Agent Loop 实例"""
    return AgentLoop(
        deepseek_client=mock_deepseek_client,
        skill_registry=mock_skill_registry,
        max_iterations=10
    )


class TestAgentLoop:
    """Agent Loop 测试"""

    def test_init(self, agent_loop):
        """测试初始化"""
        assert agent_loop.max_iterations == 10
        assert agent_loop.client is not None
        assert agent_loop.skill_registry is not None

    @pytest.mark.asyncio
    async def test_run_simple_response(self, agent_loop, mock_deepseek_client):
        """测试简单响应（不调用工具）"""
        # Mock 响应
        mock_response = Mock()
        mock_response.content = "Hello! How can I help you?"
        mock_response.stop_reason = "stop"

        mock_deepseek_client.chat = AsyncMock(return_value=mock_response)

        # 创建会话
        session = SessionContext(session_id="test-1")

        # 运行
        result = await agent_loop.run("Hello", session)

        # 验证
        assert result == "Hello! How can I help you?"
        mock_deepseek_client.chat.assert_called_once()

    @pytest.mark.asyncio
    async def test_run_with_tool_call(self, agent_loop, mock_deepseek_client):
        """测试工具调用"""
        # Mock 第一次响应（工具调用）
        mock_tool_response = Mock()
        mock_tool_response.stop_reason = "tool_use"
        mock_tool_response.tool_calls = [
            Mock(id="call-1", function=Mock(name="test-skill", arguments=Mock(get=Mock(return_value="test task"))))
        ]

        # Mock 第二次响应（最终响应）
        mock_final_response = Mock()
        mock_final_response.content = "Task completed!"
        mock_final_response.stop_reason = "stop"

        mock_deepseek_client.chat = AsyncMock(
            side_effect=[mock_tool_response, mock_final_response]
        )

        # 创建会话
        session = SessionContext(session_id="test-2")

        # 运行
        result = await agent_loop.run("Use test skill", session)

        # 验证
        assert result == "Task completed!"
        assert mock_deepseek_client.chat.call_count == 2


class TestPromptBuilder:
    """Prompt Builder 测试"""

    @pytest.fixture
    def prompt_builder(self, mock_skill_registry):
        """Prompt Builder 实例"""
        return PromptBuilder(mock_skill_registry)

    def test_build(self, prompt_builder):
        """测试构建提示词"""
        prompt = prompt_builder.build()

        # 验证包含必要部分
        assert "DeepSeek Skills Agent" in prompt
        assert "你的工具箱" in prompt
        assert "工作原则" in prompt
        assert "决策示例" in prompt
        assert "test-skill" in prompt

    def test_group_by_category(self, prompt_builder):
        """测试按分类组织"""
        skills = [
            SkillMetadata(
                name="skill1",
                description="Skill 1",
                usage_hint="Test 1",
                category="分类A",
                local_path="/tmp/1",
                skill_file="/tmp/1/SKILL.md"
            ),
            SkillMetadata(
                name="skill2",
                description="Skill 2",
                usage_hint="Test 2",
                category="分类B",
                local_path="/tmp/2",
                skill_file="/tmp/2/SKILL.md"
            ),
            SkillMetadata(
                name="skill3",
                description="Skill 3",
                usage_hint="Test 3",
                category="分类A",
                local_path="/tmp/3",
                skill_file="/tmp/3/SKILL.md"
            )
        ]

        groups = prompt_builder._group_by_category(skills)

        # 验证
        assert "分类A" in groups
        assert "分类B" in groups
        assert len(groups["分类A"]) == 2
        assert len(groups["分类B"]) == 1


class TestSessionContext:
    """Session Context 测试"""

    def test_create(self):
        """测试创建会话"""
        session = SessionContext(session_id="test-1")

        assert session.session_id == "test-1"
        assert len(session.messages) == 0

    def test_add_message(self):
        """测试添加消息"""
        session = SessionContext(session_id="test-1")
        session.messages.append({"role": "user", "content": "Hello"})

        assert len(session.messages) == 1
        assert session.messages[0]["role"] == "user"


class TestSkillRegistry:
    """Skill Registry 测试"""

    def test_register_and_get(self):
        """测试注册和获取技能"""
        registry = SkillRegistry(":memory:")

        skill = SkillMetadata(
            name="test-skill",
            description="Test",
            usage_hint="Test",
            category="Test",
            local_path="/tmp/test",
            skill_file="/tmp/test/SKILL.md"
        )

        registry.register(skill)

        # 验证
        retrieved = registry.get("test-skill")
        assert retrieved is not None
        assert retrieved.name == "test-skill"

    def test_list_all(self):
        """测试列出所有技能"""
        registry = SkillRegistry(":memory:")

        skill1 = SkillMetadata(
            name="skill1",
            description="Skill 1",
            usage_hint="Test 1",
            category="A",
            local_path="/tmp/1",
            skill_file="/tmp/1/SKILL.md"
        )

        skill2 = SkillMetadata(
            name="skill2",
            description="Skill 2",
            usage_hint="Test 2",
            category="B",
            local_path="/tmp/2",
            skill_file="/tmp/2/SKILL.md"
        )

        registry.register(skill1)
        registry.register(skill2)

        skills = registry.list_all()
        assert len(skills) == 2
