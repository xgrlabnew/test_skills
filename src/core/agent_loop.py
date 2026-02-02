"""
Agent Loop - Claude Code 风格的核心循环

这是整个系统的核心，采用 Claude Code 的 Agent Loop 架构。
不使用传统的"意图识别器"，而是让 LLM 通过精心设计的系统提示词自主决策。
"""

import asyncio
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from datetime import datetime

from src.llm.deepseek import DeepSeekClient
from src.llm.tool_converter import ToolConverter
from src.skills_engine.registry import SkillRegistry
from src.skills_engine.executor import SkillExecutor
from .prompt_builder import PromptBuilder


@dataclass
class SessionContext:
    """会话上下文"""
    session_id: str
    messages: List[Dict] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    last_activity: datetime = field(default_factory=datetime.now)


class AgentLoop:
    """
    Agent 循环控制器

    这是核心的 Agent 循环，负责：
    1. 构建系统提示词（包含所有技能描述）
    2. 调用 DeepSeek API
    3. 处理 Function Calling
    4. 执行技能
    5. 持续迭代直到任务完成
    """

    def __init__(
        self,
        deepseek_client: DeepSeekClient,
        skill_registry: SkillRegistry,
        max_iterations: int = 10
    ):
        self.client = deepseek_client
        self.skill_registry = skill_registry
        self.prompt_builder = PromptBuilder(skill_registry)
        self.tool_converter = ToolConverter()
        self.skill_executor = SkillExecutor(deepseek_client)
        self.max_iterations = max_iterations

    async def run(self, user_input: str, session: SessionContext) -> str:
        """
        运行 Agent 循环

        Args:
            user_input: 用户输入
            session: 会话上下文

        Returns:
            最终响应内容
        """
        # 构建消息历史
        messages = session.messages + [
            {"role": "user", "content": user_input}
        ]

        # 获取系统提示词（动态生成，包含所有技能描述）
        system_prompt = self.prompt_builder.build()

        # 获取所有 tools（将技能转换为 Function Calling 格式）
        tools = self.tool_converter.convert_all(
            self.skill_registry.list_all()
        )

        # DeepSeek 自主决策
        response = await self.client.chat(
            messages=messages,
            system_prompt=system_prompt,
            tools=tools,
            temperature=0.7
        )

        # Agent Loop: 持续处理直到没有 tool_use
        iteration = 0
        while response.stop_reason == "tool_use" and iteration < self.max_iterations:
            iteration += 1

            # 处理所有工具调用
            for tool_call in response.tool_calls:
                result = await self._execute_tool(tool_call)
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })

            # 继续对话
            response = await self.client.chat(
                messages=messages,
                system_prompt=system_prompt,
                tools=tools
            )

        return response.content

    async def _execute_tool(self, tool_call) -> str:
        """
        执行工具调用

        Args:
            tool_call: 工具调用对象

        Returns:
            执行结果
        """
        skill_name = tool_call.function.name
        arguments = tool_call.function.arguments
        task = arguments.get("task", "")

        try:
            # 加载技能
            skill = await self.skill_registry.load(skill_name)

            # 执行技能
            result = await self.skill_executor.execute(skill, task)

            return result

        except Exception as e:
            # 返回错误信息给 LLM
            return f"Error executing skill {skill_name}: {str(e)}"
