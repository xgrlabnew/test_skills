"""
技能执行器

负责执行技能并返回结果
"""

from typing import Dict
from .registry import SkillMetadata


class SkillExecutor:
    """
    技能执行器

    执行技能并处理结果
    """

    def __init__(self, deepseek_client):
        self.client = deepseek_client

    async def execute(self, skill: str | SkillMetadata, task: str) -> str:
        """
        执行技能

        Args:
            skill: 技能元数据或技能内容
            task: 任务描述

        Returns:
            执行结果
        """
        # 如果传入的是技能名称，需要先加载
        if isinstance(skill, str):
            # 这里需要从 registry 加载
            # 暂时返回占位符
            skill_content = skill
        else:
            # 读取技能文件
            from pathlib import Path
            skill_file = Path(skill.skill_file)
            if skill_file.exists():
                skill_content = skill_file.read_text(encoding='utf-8')
            else:
                skill_content = skill.description

        # 构建系统提示词（使用技能内容）
        system_prompt = f"""你是一个专业的技能助手，专门执行以下任务：

# 技能说明

{skill_content}

请根据以上技能说明，完成用户指定的任务。
"""

        # 调用 DeepSeek 执行任务
        messages = [
            {"role": "user", "content": task}
        ]

        response = await self.client.chat(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.7
        )

        return response.content
