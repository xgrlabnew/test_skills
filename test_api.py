#!/usr/bin/env python3
"""
测试 DeepSeek API 连接
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
import anthropic

def test_api_key(api_key: str):
    """测试 API Key 是否有效"""
    print(f"测试 API Key: {api_key[:10]}...")

    try:
        client = anthropic.Anthropic(
            api_key=api_key,
            base_url="https://api.deepseek.com"
        )

        response = client.messages.create(
            model='deepseek-chat',
            max_tokens=100,
            messages=[{
                'role': 'user',
                'content': 'Hello! 请回复"连接成功"'
            }]
        )

        print(f"✓ API 连接成功!")
        print(f"响应: {response.content[0].text}")
        return True

    except Exception as e:
        print(f"✗ API 连接失败: {e}")
        return False


def main():
    print("=" * 60)
    print("DeepSeek API 连接测试")
    print("=" * 60)
    print()

    # 加载 .env 文件
    load_dotenv()
    api_key = os.environ.get('DEEPSEEK_API_KEY')

    if not api_key or api_key == 'your_api_key_here':
        print("⚠️  请先在 .env 文件中设置有效的 DEEPSEEK_API_KEY")
        print()
        print("你可以:")
        print("1. 编辑 .env 文件")
        print("2. 或者在这里输入 API Key 进行测试")
        print()

        test_key = input("请输入 API Key (或按 Enter 跳过): ").strip()
        if test_key:
            success = test_api_key(test_key)
            if success:
                print("\n✓ API Key 有效！请更新到 .env 文件")
            return

    else:
        success = test_api_key(api_key)
        if success:
            print("\n" + "=" * 60)
            print("✓ 配置正确！可以运行程序了")
            print("=" * 60)
            print()
            print("运行命令:")
            print("  python src/main.py")


if __name__ == "__main__":
    main()
