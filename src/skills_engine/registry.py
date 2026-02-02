"""
技能注册表

管理所有已安装技能的元数据
"""

from typing import List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import json


@dataclass
class SkillMetadata:
    """技能元数据"""
    name: str
    description: str
    usage_hint: str
    category: str
    local_path: str
    skill_file: str
    version: str = ""
    installed_at: datetime = field(default_factory=datetime.now)

    @classmethod
    def from_dict(cls, data: dict) -> 'SkillMetadata':
        """从字典创建"""
        return cls(
            name=data['name'],
            description=data['description'],
            usage_hint=data['usage_hint'],
            category=data['category'],
            local_path=data['local_path'],
            skill_file=data['skill_file'],
            version=data.get('version', ''),
            installed_at=datetime.fromisoformat(data['installed_at']) if data.get('installed_at') else datetime.now()
        )


class SkillRegistry:
    """
    技能注册表

    负责管理所有已安装技能的元数据
    """

    def __init__(self, registry_file: str = "./data/registry.json"):
        self.registry_file = Path(registry_file)
        self.skills: dict = {}  # name -> SkillMetadata
        self._load()

    def _load(self):
        """从文件加载注册表"""
        if self.registry_file.exists():
            with open(self.registry_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for name, skill_data in data.items():
                    self.skills[name] = SkillMetadata.from_dict(skill_data)

    def _save(self):
        """保存注册表到文件"""
        self.registry_file.parent.mkdir(parents=True, exist_ok=True)

        data = {}
        for name, skill in self.skills.items():
            data[name] = {
                'name': skill.name,
                'description': skill.description,
                'usage_hint': skill.usage_hint,
                'category': skill.category,
                'local_path': skill.local_path,
                'skill_file': skill.skill_file,
                'version': skill.version,
                'installed_at': skill.installed_at.isoformat()
            }

        with open(self.registry_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def register(self, skill: SkillMetadata):
        """
        注册技能

        Args:
            skill: 技能元数据
        """
        self.skills[skill.name] = skill
        self._save()

    def list_all(self) -> List[SkillMetadata]:
        """
        获取所有技能

        Returns:
            技能元数据列表
        """
        return list(self.skills.values())

    def get(self, name: str) -> Optional[SkillMetadata]:
        """
        获取指定技能

        Args:
            name: 技能名称

        Returns:
            技能元数据，如果不存在返回 None
        """
        return self.skills.get(name)

    async def load(self, name: str):
        """
        加载技能内容

        Args:
            name: 技能名称

        Returns:
            技能内容
        """
        skill = self.get(name)
        if not skill:
            raise ValueError(f"Skill {name} not found")

        skill_file = Path(skill.skill_file)
        if not skill_file.exists():
            raise FileNotFoundError(f"Skill file not found: {skill_file}")

        with open(skill_file, 'r', encoding='utf-8') as f:
            content = f.read()

        return content
