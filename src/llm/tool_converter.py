"""
Tool 转换器

将技能元数据转换为 DeepSeek Function Calling 格式
"""

from typing import List, Dict
from src.skills_engine.registry import SkillMetadata


class ToolConverter:
    """
    Tool 转换器

    将技能元数据转换为 DeepSeek Function Calling 所需的格式
    """

    def convert(self, skill: SkillMetadata) -> Dict:
        """
        转换单个技能为 Tool 格式

        Args:
            skill: 技能元数据

        Returns:
            Tool 定义字典
        """
        return {
            "type": "function",
            "function": {
                "name": skill.name,
                "description": f"{skill.description}\n\n使用场景：{skill.usage_hint}",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task": {
                            "type": "string",
                            "description": "具体的任务描述"
                        }
                    },
                    "required": ["task"]
                }
            }
        }

    def convert_all(self, skills: List[SkillMetadata]) -> List[Dict]:
        """
        转换所有技能为 Tool 格式

        Args:
            skills: 技能元数据列表

        Returns:
            Tool 定义列表
        """
        return [self.convert(skill) for skill in skills]
