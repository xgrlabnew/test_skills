"""
技能管理器

管理技能的下载、安装、更新
"""

from pathlib import Path
from typing import List, Optional
import subprocess
import shutil


class SkillManager:
    """
    技能管理器

    负责：
    - 从 GitHub 克隆技能仓库
    - 更新已安装的技能
    - 安装新技能
    """

    def __init__(self, skills_dir: str = "./skills"):
        self.skills_dir = Path(skills_dir)
        self.skills_dir.mkdir(parents=True, exist_ok=True)

    def install_from_github(
        self,
        repo: str,
        target_dir: Optional[str] = None,
        branch: str = "main"
    ) -> bool:
        """
        从 GitHub 安装技能仓库

        Args:
            repo: 仓库地址 (如 "anthropics/skills")
            target_dir: 目标目录 (如 "skills/official")
            branch: 分支名

        Returns:
            是否成功
        """
        if target_dir is None:
            # 从仓库名推断目标目录
            repo_name = repo.split('/')[-1]
            target_dir = str(self.skills_dir / repo_name)

        target_path = Path(target_dir)
        target_path.parent.mkdir(parents=True, exist_ok=True)

        url = f"https://github.com/{repo}.git"

        try:
            print(f"Cloning {url} to {target_path}...")

            result = subprocess.run(
                ["git", "clone", "--depth", "1", "-b", branch, url, str(target_path)],
                capture_output=True,
                text=True,
                timeout=300
            )

            if result.returncode == 0:
                print(f"Successfully cloned {repo}")
                return True
            else:
                print(f"Failed to clone {repo}: {result.stderr}")
                return False

        except subprocess.TimeoutExpired:
            print(f"Timeout while cloning {repo}")
            return False
        except Exception as e:
            print(f"Error cloning {repo}: {e}")
            return False

    def update(self, skill_path: str) -> bool:
        """
        更新已安装的技能

        Args:
            skill_path: 技能路径

        Returns:
            是否成功
        """
        path = Path(skill_path)

        if not (path / ".git").exists():
            print(f"{skill_path} is not a git repository, skipping update")
            return False

        try:
            print(f"Updating {skill_path}...")

            result = subprocess.run(
                ["git", "pull"],
                cwd=str(path),
                capture_output=True,
                text=True,
                timeout=60
            )

            if result.returncode == 0:
                print(f"Successfully updated {skill_path}")
                return True
            else:
                print(f"Failed to update {skill_path}: {result.stderr}")
                return False

        except subprocess.TimeoutExpired:
            print(f"Timeout while updating {skill_path}")
            return False
        except Exception as e:
            print(f"Error updating {skill_path}: {e}")
            return False

    def update_all(self) -> dict:
        """
        更新所有已安装的技能

        Returns:
            更新结果统计
        """
        results = {
            'success': 0,
            'failed': 0,
            'skipped': 0
        }

        # 遍历所有子目录
        for item in self.skills_dir.iterdir():
            if not item.is_dir() or item.name.startswith('.'):
                continue

            # 检查是否是 git 仓库
            if (item / ".git").exists():
                if self.update(str(item)):
                    results['success'] += 1
                else:
                    results['failed'] += 1
            else:
                results['skipped'] += 1

        return results

    def install_from_config(self, sources: List[dict]) -> dict:
        """
        根据配置批量安装技能

        Args:
            sources: 技能源配置列表

        Returns:
            安装结果统计
        """
        results = {
            'success': 0,
            'failed': 0
        }

        for source in sources:
            repo = source.get('repo')
            branch = source.get('branch', 'main')
            local_dir = source.get('local_dir')

            if not repo:
                continue

            # 如果指定了 local_dir，使用绝对路径
            if local_dir:
                if not Path(local_dir).is_absolute():
                    target_dir = str(self.skills_dir / local_dir)
                else:
                    target_dir = local_dir
            else:
                target_dir = None

            if self.install_from_github(repo, target_dir, branch):
                results['success'] += 1
            else:
                results['failed'] += 1

        return results

    def remove(self, skill_path: str) -> bool:
        """
        删除已安装的技能

        Args:
            skill_path: 技能路径

        Returns:
            是否成功
        """
        path = Path(skill_path)

        if not path.exists():
            print(f"{skill_path} does not exist")
            return False

        try:
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()

            print(f"Successfully removed {skill_path}")
            return True

        except Exception as e:
            print(f"Error removing {skill_path}: {e}")
            return False

    def list_installed(self) -> List[dict]:
        """
        列出已安装的技能

        Returns:
            技能信息列表
        """
        installed = []

        for item in self.skills_dir.iterdir():
            if not item.is_dir() or item.name.startswith('.'):
                continue

            info = {
                'name': item.name,
                'path': str(item),
                'is_git': (item / ".git").exists()
            }

            # 如果是 git 仓库，获取更多信息
            if info['is_git']:
                try:
                    result = subprocess.run(
                        ["git", "log", "-1", "--format=%H %cd", "--date=short"],
                        cwd=str(item),
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    if result.returncode == 0:
                        commit, date = result.stdout.strip().split(' ', 1)
                        info['last_commit'] = commit[:8]
                        info['last_update'] = date
                except:
                    pass

            installed.append(info)

        return installed
