"""
技能扫描器

扫描 skills 目录，自动发现和解析技能
"""

from pathlib import Path
from typing import List, Optional
import re
import yaml


class SkillScanner:
    """
    技能扫描器

    自动扫描 skills 目录，解析 SKILL.md 文件，
    提取技能元数据（name, description, category 等）
    """

    def __init__(self, skills_dir: str = "./skills"):
        self.skills_dir = Path(skills_dir)

    def scan_all(self) -> List[dict]:
        """
        扫描所有技能目录

        Returns:
            技能元数据列表
        """
        skills = []

        # 扫描所有子目录
        for category_dir in self.skills_dir.iterdir():
            if not category_dir.is_dir() or category_dir.name.startswith('.'):
                continue

            # 扫描该分类下的所有技能
            category_skills = self._scan_category(category_dir)
            skills.extend(category_skills)

        return skills

    def _scan_category(self, category_dir: Path) -> List[dict]:
        """
        扫描单个分类目录

        Args:
            category_dir: 分类目录路径

        Returns:
            技能元数据列表
        """
        skills = []
        category = self._get_category_name(category_dir)

        # 遍历该目录下的所有子目录（每个子目录是一个技能）
        for skill_dir in category_dir.iterdir():
            if not skill_dir.is_dir() or skill_dir.name.startswith('.'):
                continue

            # 查找 SKILL.md
            skill_file = skill_dir / "SKILL.md"
            if skill_file.exists():
                metadata = self._parse_skill_md(skill_file, category, skill_dir)
                if metadata:
                    skills.append(metadata)

        return skills

    def _parse_skill_md(self, skill_file: Path, category: str, skill_dir: Path) -> Optional[dict]:
        """
        解析 SKILL.md 文件

        Args:
            skill_file: SKILL.md 文件路径
            category: 分类名称
            skill_dir: 技能目录路径

        Returns:
            技能元数据字典，解析失败返回 None
        """
        try:
            content = skill_file.read_text(encoding='utf-8')

            # 解析 frontmatter (YAML)
            metadata = self._parse_frontmatter(content)

            # 如果没有 frontmatter，从内容中推断
            if not metadata:
                metadata = self._infer_metadata(content, skill_dir.name)

            # 补充其他信息
            metadata['category'] = category
            metadata['local_path'] = str(skill_dir)
            metadata['skill_file'] = str(skill_file)
            metadata['usage_hint'] = metadata.get('usage_hint', self._generate_usage_hint(content))

            return metadata

        except Exception as e:
            print(f"Error parsing {skill_file}: {e}")
            return None

    def _parse_frontmatter(self, content: str) -> Optional[dict]:
        """
        解析 YAML frontmatter

        Args:
            content: SKILL.md 内容

        Returns:
            元数据字典，如果没有 frontmatter 返回 None
        """
        # 检查是否有 YAML frontmatter
        match = re.match(r'^---\n(.*?)\n---\n', content, re.DOTALL)
        if not match:
            return None

        try:
            frontmatter = yaml.safe_load(match.group(1))
            if isinstance(frontmatter, dict):
                return {
                    'name': frontmatter.get('name', ''),
                    'description': frontmatter.get('description', ''),
                    'version': frontmatter.get('version', ''),
                    'usage_hint': frontmatter.get('usage_hint', '')
                }
        except:
            pass

        return None

    def _infer_metadata(self, content: str, skill_dir_name: str) -> dict:
        """
        从内容推断元数据

        Args:
            content: SKILL.md 内容
            skill_dir_name: 技能目录名

        Returns:
            推断的元数据字典
        """
        # 使用目录名作为技能名
        name = skill_dir_name

        # 从第一行标题获取描述
        description = name
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('#'):
                description = line.lstrip('#').strip()
                break

        return {
            'name': name,
            'description': description,
            'version': '',
            'usage_hint': f'使用 {name} 技能'
        }

    def _generate_usage_hint(self, content: str) -> str:
        """
        从内容生成使用场景提示

        Args:
            content: SKILL.md 内容

        Returns:
            使用场景提示
        """
        # 查找 "Usage" 或 "使用" 章节
        usage_match = re.search(r'(?:## Usage|## 使用|### Usage|### 使用)\n+(.*?)(?:\n##|\n###|$)', content, re.DOTALL)
        if usage_match:
            usage_text = usage_match.group(1).strip()
            # 取第一行作为提示
            lines = usage_text.split('\n')
            if lines:
                return lines[0].strip()

        # 如果没有找到，返回默认提示
        return "当用户需要此功能时调用"

    def _get_category_name(self, category_dir: Path) -> str:
        """
        获取分类名称

        Args:
            category_dir: 分类目录路径

        Returns:
            分类名称
        """
        # 映射目录名到友好的分类名
        mapping = {
            'official': '官方文档技能',
            'community': '社区技能',
            'custom': '自定义技能'
        }

        return mapping.get(category_dir.name, category_dir.name)

    def scan_and_export(self, output_file: str = "./data/skills_list.json"):
        """
        扫描并导出技能列表

        Args:
            output_file: 输出文件路径
        """
        skills = self.scan_all()

        import json
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(skills, f, indent=2, ensure_ascii=False)

        print(f"Exported {len(skills)} skills to {output_file}")
        return skills
