"""
演示脚本 - 展示核心功能
"""

import os
import sys

# 设置测试 API Key
os.environ['DEEPSEEK_API_KEY'] = 'test_key_demo'

from src.config import Config
from src.skills_engine.registry import SkillRegistry
from src.core.prompt_builder import PromptBuilder


def main():
    print("=" * 60)
    print("DeepSeek Skills Console - 核心功能演示")
    print("=" * 60)
    print()

    # 1. 加载配置
    print("1. 加载配置...")
    config = Config.load()
    print(f"   ✓ 应用名称: {config.app.name}")
    print(f"   ✓ 版本: {config.app.version}")
    print(f"   ✓ Agent 最大迭代: {config.agent.max_iterations}")
    print()

    # 2. 技能统计
    print("2. 技能统计...")
    registry = SkillRegistry('./data/registry.json')
    skills = registry.list_all()
    print(f"   ✓ 总技能数: {len(skills)}")

    # 按分类统计
    by_category = {}
    for skill in skills:
        cat = skill.category
        if cat not in by_category:
            by_category[cat] = []
        by_category[cat].append(skill)

    print("\n   按分类统计:")
    for category, cat_skills in sorted(by_category.items()):
        print(f"     • {category}: {len(cat_skills)} 个技能")

    print()

    # 3. 系统提示词
    print("3. 系统提示词...")
    prompt_builder = PromptBuilder(registry)
    prompt = prompt_builder.build()
    print(f"   ✓ 提示词长度: {len(prompt)} 字符")
    print(f"   ✓ 包含技能描述: {len(skills)} 个")
    print()

    # 4. 展示部分技能
    print("4. 部分技能示例:")
    for category in sorted(by_category.keys())[:3]:
        print(f"\n   {category}:")
        for skill in by_category[category][:3]:
            print(f"     • {skill.name}: {skill.description[:50]}...")

    print()
    print("=" * 60)
    print("✓ 所有核心组件运行正常!")
    print()
    print("要使用完整功能，请:")
    print("1. 在 .env 文件中设置 DEEPSEEK_API_KEY")
    print("2. 运行: python src/main.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
