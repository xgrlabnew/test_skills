"""
系统提示词构建器

负责构建包含所有技能描述的系统提示词。
这是 Agent Loop 架构的核心组件之一。
"""

from typing import List, Dict
from src.skills_engine.registry import SkillRegistry


class PromptBuilder:
    """
    系统提示词构建器

    动态生成包含所有技能描述的系统提示词，
    让 DeepSeek 能够自主决策何时调用哪个技能。
    """

    def __init__(self, skill_registry: SkillRegistry):
        self.skill_registry = skill_registry

    def build(self) -> str:
        """
        构建系统提示词

        Returns:
            完整的系统提示词字符串
        """
        # 获取所有技能
        skills = self.skill_registry.list_all()

        # 按分类组织
        by_category = self._group_by_category(skills)

        # 构建提示词
        prompt = self._build_header()

        # 为每个分类生成技能描述
        for category, skills_list in by_category.items():
            prompt += f"\n### {category}\n\n"
            for skill in skills_list:
                prompt += self._format_skill(skill)

        # 添加工作原则和决策示例
        prompt += self._build_principles()
        prompt += self._build_examples()

        return prompt

    def _build_header(self) -> str:
        """构建提示词头部"""
        return """# DeepSeek Skills Agent

你是一个智能助手，拥有丰富的技能来帮助用户完成任务。

## 你的工具箱

"""

    def _format_skill(self, skill) -> str:
        """格式化单个技能描述"""
        return f"""**{skill.name}**
- 描述：{skill.description}
- 使用场景：{skill.usage_hint}
- 参数：{{"task": "任务描述"}}

"""

    def _build_principles(self) -> str:
        """构建工作原则"""
        return """
## 工作原则

1. **理解用户意图**：仔细分析用户真正想要什么
2. **选择合适的工具**：基于用户需求选择最匹配的技能
3. **不要过度使用**：
   - 简单问题直接回答（如"写个排序算法"）
   - 明确不需要技能时不要调用
4. **可以组合工具**：复杂任务可以调用多个技能
5. **遵循技能指令**：调用技能时，严格按照技能的 SKILL.md 指导
"""

    def _build_examples(self) -> str:
        """构建决策示例"""
        return """
## 决策示例

- "你有什么技能？" → 直接列出所有技能
- "帮我检查代码质量" → 调用 ln-620-codebase-auditor
- "写一个冒泡排序" → 直接编写代码（不调用技能）
- "用审计工具检查一下" → 调用 ln-620-codebase-auditor
- "帮我生成项目文档" → 调用 ln-100-documents-pipeline
- "审计代码并生成文档" → 并行调用多个技能
- "分析这个 PDF 并总结" → 调用 pdf 技能，然后总结内容
"""

    def _group_by_category(self, skills: List) -> Dict[str, List]:
        """按分类组织技能"""
        groups = {}
        for skill in skills:
            if skill.category not in groups:
                groups[skill.category] = []
            groups[skill.category].append(skill)
        return groups
