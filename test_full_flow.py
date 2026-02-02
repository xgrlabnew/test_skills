#!/usr/bin/env python3
"""
完整流程测试 - 包含技能执行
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


async def test_full_flow():
    """测试完整流程"""

    print("=" * 70)
    print("完整流程测试")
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
    test_question = "帮我创建一个简单的 Excel 文件"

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

        # Agent Loop: 处理工具调用
        iteration = 0
        max_iterations = 10

        while response.stop_reason == "tool_calls" and iteration < max_iterations:
            iteration += 1

            # 首先添加 assistant 消息（包含 tool_calls）
            messages.append({
                "role": "assistant",
                "content": response.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": tc.type,
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    }
                    for tc in response.tool_calls
                ]
            })

            # 然后执行所有工具调用
            for tool_call in response.tool_calls:
                skill_name = tool_call.function.name
                task = tool_call.function.get("task", "")

                print(f"🔧 调用技能: {skill_name}")
                print(f"📋 任务: {task[:100]}...\n")

                try:
                    # 加载并执行技能
                    skill = await registry.load(skill_name)
                    result = await skill_executor.execute(skill, task)

                    print(f"✅ 技能执行完成\n")
                    print(f"📊 执行结果:\n{result[:500]}...\n")

                    # 添加工具响应到历史
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })

                except Exception as e:
                    error_msg = f"技能执行失败: {str(e)}"
                    print(f"❌ {error_msg}\n")

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": error_msg
                    })

            # 继续对话
            print("🤔 DeepSeek 继续思考...\n")
            response = await client.chat(
                messages=messages,
                system_prompt=system_prompt,
                tools=tools
            )

        # 显示最终响应
        print(f"🤖 DeepSeek 最终响应:\n{response.content}\n")

    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_full_flow())
