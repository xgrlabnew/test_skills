#!/usr/bin/env python3
"""
DeepSeek Skills Console - 交互式聊天程序

基于 Claude Code Agent Loop 架构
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


async def chat_loop():
    """聊天循环"""
    print("=" * 70)
    print(" DeepSeek Skills Console v2.0 ".center(70))
    print(" Powered by Agent Loop Architecture (Claude Code style) ".center(70))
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
    print(f"✓ API: {config.deepseek_base_url}")
    print(f"✓ 模型: {config.deepseek_model}")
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

    # 会话历史
    messages = []

    # 初始化技能执行器
    skill_executor = SkillExecutor(client)

    print("=" * 70)
    print(" 程序已就绪！你可以：")
    print("   • 输入问题与 DeepSeek 对话")
    print("   • DeepSeek 会自主决定是否使用技能")
    print("   • 输入 'exit' 或 'quit' 退出")
    print("=" * 70)
    print()

    while True:
        try:
            # 获取用户输入
            user_input = input("You> ").strip()

            if not user_input:
                continue

            if user_input.lower() in ['exit', 'quit', 'q', '退出', 'exit']:
                print("\n再见！👋\n")
                break

            # 添加到历史
            messages.append({
                "role": "user",
                "content": user_input
            })

            # 调用 DeepSeek
            print("\n🤔 DeepSeek 思考中...\n")

            try:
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
                        print(f"📋 任务: {task}\n")

                        try:
                            # 加载并执行技能
                            skill = await registry.load(skill_name)
                            result = await skill_executor.execute(skill, task)

                            print(f"✅ 技能执行完成\n")
                            print(f"📊 执行结果:\n{result}\n")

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
                print(f"🤖 DeepSeek:\n{response.content}\n")

                # 添加响应到历史
                messages.append({
                    "role": "assistant",
                    "content": response.content
                })

            except Exception as e:
                print(f"❌ 错误: {e}\n")

        except KeyboardInterrupt:
            print("\n\n再见！👋\n")
            break
        except Exception as e:
            print(f"\n❌ 错误: {e}\n")


if __name__ == "__main__":
    try:
        asyncio.run(chat_loop())
    except KeyboardInterrupt:
        print("\n\n程序已退出")
