#!/usr/bin/env python3
"""
测试工具调用功能
"""

import asyncio
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

from src.config import Config
from src.llm.deepseek import DeepSeekClient
from src.skills_engine.registry import SkillRegistry
from src.core.prompt_builder import PromptBuilder
from src.llm.tool_converter import ToolConverter
from src.skills_engine.executor import SkillExecutor


async def test_tool_calling():
    """测试工具调用"""

    print("=" * 70)
    print("测试工具调用功能")
    print("=" * 70)
    print()

    # 加载配置
    config = Config.load()

    # 初始化 DeepSeek 客户端
    client = DeepSeekClient(
        api_key=config.deepseek_api_key,
        base_url=config.deepseek_base_url,
        model=config.deepseek_model
    )

    # 加载技能
    registry = SkillRegistry('./data/registry.json')
    skills = registry.list_all()

    print(f"✓ 已加载 {len(skills)} 个技能")
    print()

    # 构建系统提示词
    prompt_builder = PromptBuilder(registry)
    system_prompt = prompt_builder.build()

    print(f"✓ 系统提示词: {len(system_prompt):,} 字符")
    print()

    # 构建工具列表
    tool_converter = ToolConverter()
    tools = tool_converter.convert_all(skills)

    print(f"✓ 已注册 {len(tools)} 个工具")
    print()

    # 初始化技能执行器
    skill_executor = SkillExecutor(client)

    # 测试问题
    test_question = "帮我创建一个 Excel 文件，包含一些示例数据"

    print(f"测试问题: {test_question}")
    print()

    # 会话历史
    messages = [{
        "role": "user",
        "content": test_question
    }]

    try:
        # 调用 DeepSeek
        print("🤔 DeepSeek 思考中...\n")

        response = await client.chat(
            messages=messages,
            system_prompt=system_prompt,
            tools=tools,
            temperature=0.7
        )

        print(f"响应状态: stop_reason={response.stop_reason}")
        print(f"是否有 tool_calls: {response.tool_calls is not None}")
        print()

        if response.tool_calls:
            print(f"检测到 {len(response.tool_calls)} 个工具调用:")
            for i, tool_call in enumerate(response.tool_calls, 1):
                print(f"  {i}. 技能: {tool_call.function.name}")
                print(f"     参数: {tool_call.function.arguments}")
                print()
        else:
            print("没有检测到工具调用")
            print(f"响应内容: {response.content}")

    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_tool_calling())
