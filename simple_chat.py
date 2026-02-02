#!/usr/bin/env python3
"""
简单的交互式测试程序
"""

import asyncio
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
from src.config import Config
from src.llm.deepseek import DeepSeekClient
from src.skills_engine.registry import SkillRegistry
from src.core.prompt_builder import PromptBuilder


async def chat_loop():
    """简单的聊天循环"""
    # 加载配置
    load_dotenv()
    config = Config.load()

    # 初始化组件
    client = DeepSeekClient(
        api_key=config.deepseek_api_key,
        base_url=config.deepseek_base_url,
        model=config.deepseek_model
    )

    # 加载技能
    registry = SkillRegistry('./data/registry.json')
    prompt_builder = PromptBuilder(registry)

    # 获取系统提示词
    system_prompt = prompt_builder.build()

    print("=" * 60)
    print("DeepSeek Skills Console - 简单交互模式")
    print("=" * 60)
    print(f"已加载 {len(registry.list_all())} 个技能")
    print(f"系统提示词: {len(system_prompt)} 字符")
    print()
    print("输入 'exit' 退出")
    print("=" * 60)
    print()

    # 会话历史
    messages = []

    while True:
        try:
            # 获取用户输入
            user_input = input("You> ").strip()

            if not user_input:
                continue

            if user_input.lower() in ['exit', 'quit', 'q']:
                print("再见！")
                break

            # 添加到历史
            messages.append({
                "role": "user",
                "content": user_input
            })

            # 调用 DeepSeek
            print("\nDeepSeek> ", end="", flush=True)

            response = await client.chat(
                messages=messages,
                system_prompt=system_prompt,
                temperature=0.7
            )

            print(response.content)
            print()

            # 添加响应到历史
            messages.append({
                "role": "assistant",
                "content": response.content
            })

        except KeyboardInterrupt:
            print("\n\n再见！")
            break
        except Exception as e:
            print(f"\n错误: {e}")
            continue


if __name__ == "__main__":
    asyncio.run(chat_loop())
