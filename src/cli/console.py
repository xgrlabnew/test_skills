"""
控制台界面

提供交互式命令行界面
"""

import asyncio
import sys
from typing import Optional
from datetime import datetime
from uuid import uuid4

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.syntax import Syntax
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory

from src.core.agent_loop import AgentLoop, SessionContext
from src.llm.deepseek import DeepSeekClient
from src.skills_engine.registry import SkillRegistry
from src.skills_engine.scanner import SkillScanner
from src.skills_engine.manager import SkillManager
from src.config import Config


class ConsoleInterface:
    """
    控制台界面

    提供用户交互界面，处理用户输入和输出
    """

    def __init__(self, config: Config):
        self.config = config
        self.console = Console()
        self.session = PromptSession(
            history=FileHistory('.console_history'),
            auto_suggest=True
        )

        # 初始化组件
        self.deepseek_client = DeepSeekClient(
            api_key=config.deepseek_api_key,
            base_url=config.deepseek_base_url,
            model=config.deepseek_model
        )

        # 修复路径：从 src 目录运行，需要调整路径
        import os
        base_dir = os.path.dirname(os.path.dirname(__file__))

        self.skill_registry = SkillRegistry(os.path.join(base_dir, 'data', 'registry.json'))
        self.skill_manager = SkillManager(os.path.join(base_dir, config.skills.skills_dir))
        self.agent_loop = AgentLoop(
            deepseek_client=self.deepseek_client,
            skill_registry=self.skill_registry,
            max_iterations=config.agent.max_iterations
        )

        # 当前会话
        self.session_context = SessionContext(
            session_id=str(uuid4()),
            messages=[]
        )

    async def start(self):
        """启动控制台"""
        self._show_welcome()

        # 扫描并注册技能
        await self._initialize_skills()

        # 主循环
        while True:
            try:
                user_input = await self._get_input()

                if not user_input:
                    continue

                # 处理特殊命令
                if await self._handle_command(user_input):
                    continue

                # 处理普通输入
                await self._process_input(user_input)

            except KeyboardInterrupt:
                self._show_goodbye()
                break
            except Exception as e:
                self.console.print(f"[red]Error: {e}[/red]")

    def _show_welcome(self):
        """显示欢迎信息"""
        welcome_text = f"""
# Welcome to {self.config.app.name} v{self.config.app.version}

**Powered by Agent Loop Architecture (Claude Code style)**

Type your message or `help` for available commands.
        """

        self.console.print(Panel(
            Markdown(welcome_text),
            title="[bold cyan]DeepSeek Skills Console[/bold cyan]",
            border_style="cyan"
        ))

    def _show_goodbye(self):
        """显示告别信息"""
        self.console.print("\n[yellow]Goodbye! See you next time.[/yellow]\n")

    async def _initialize_skills(self):
        """初始化技能"""
        self.console.print("[dim]Scanning and registering skills...[/dim]")

        # 扫描技能（从 src 目录，需要调整路径）
        import os
        skills_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), self.config.skills.skills_dir)
        scanner = SkillScanner(skills_dir)
        skills = scanner.scan_all()

        # 注册到注册表
        for skill_data in skills:
            from src.skills_engine.registry import SkillMetadata
            skill = SkillMetadata(
                name=skill_data['name'],
                description=skill_data['description'],
                usage_hint=skill_data['usage_hint'],
                category=skill_data['category'],
                local_path=skill_data['local_path'],
                skill_file=skill_data['skill_file'],
                version=skill_data.get('version', '')
            )
            self.skill_registry.register(skill)

        self.console.print(f"[green]✓ Registered {len(skills)} skills[/green]\n")

    async def _get_input(self) -> str:
        """获取用户输入"""
        try:
            user_input = await self.session.prompt_async(
                "[bold blue]You[/bold blue]> "
            )
            return user_input.strip()
        except EOFError:
            return "exit"

    async def _handle_command(self, user_input: str) -> bool:
        """
        处理特殊命令

        Args:
            user_input: 用户输入

        Returns:
            是否是特殊命令（True 表示已处理，不需要继续处理）
        """
        command = user_input.lower().strip()

        # 退出命令
        if command in ['exit', 'quit', 'q']:
            self._show_goodbye()
            sys.exit(0)

        # 帮助命令
        elif command in ['help', 'h', '?']:
            self._show_help()
            return True

        # 技能列表命令
        elif command in ['skills', 'list skills', '你有什么技能']:
            self._show_skills()
            return True

        # 更新技能命令
        elif command in ['update skills', '更新技能']:
            await self._update_skills()
            return True

        # 清空会话
        elif command in ['clear', 'cls', '清空']:
            self.session_context.messages = []
            self.console.print("[green]✓ Session cleared[/green]")
            return True

        # 会话历史
        elif command in ['history', '历史']:
            self._show_history()
            return True

        return False

    async def _process_input(self, user_input: str):
        """
        处理普通输入

        Args:
            user_input: 用户输入
        """
        # 显示"思考中"提示
        with self.console.status("[bold yellow]Thinking...[/bold yellow]"):
            try:
                # 运行 Agent Loop
                response = await self.agent_loop.run(
                    user_input,
                    self.session_context
                )

                # 更新会话历史
                self.session_context.messages.append({
                    "role": "user",
                    "content": user_input
                })
                self.session_context.messages.append({
                    "role": "assistant",
                    "content": response
                })

                # 显示响应
                self._show_response(response)

            except Exception as e:
                self.console.print(f"[red]Error: {e}[/red]")

    def _show_response(self, response: str):
        """
        显示响应

        Args:
            response: 响应内容
        """
        # 检测是否是代码块
        if '```' in response:
            # 使用 Markdown 渲染
            self.console.print(Panel(
                Markdown(response),
                border_style="blue"
            ))
        else:
            # 普通文本
            self.console.print(f"\n[bold white]{response}[/bold white]\n")

    def _show_help(self):
        """显示帮助信息"""
        help_text = """
## Available Commands

### General Commands
- `help`, `h`, `?` - Show this help message
- `exit`, `quit`, `q` - Exit the program
- `clear` - Clear session history

### Skills Commands
- `skills` - List all available skills
- `update skills` - Update all skills from GitHub

### Session Commands
- `history` - Show session history

### Natural Language
Just type your message! DeepSeek will understand and decide whether to use skills.

## Examples

- "Write a quicksort algorithm" - Direct answer
- "Check code quality" - Will call ln-620-codebase-auditor skill
- "What skills do you have?" - List all skills
- "Audit code and generate docs" - Will call multiple skills
        """

        self.console.print(Panel(
            Markdown(help_text),
            title="[bold]Help[/bold]",
            border_style="green"
        ))

    def _show_skills(self):
        """显示技能列表"""
        skills = self.skill_registry.list_all()

        # 按分类组织
        by_category = {}
        for skill in skills:
            if skill.category not in by_category:
                by_category[skill.category] = []
            by_category[skill.category].append(skill)

        # 显示
        for category, category_skills in by_category.items():
            self.console.print(f"\n[bold cyan]{category}[/bold cyan] ({len(category_skills)} skills)")
            for skill in category_skills:
                self.console.print(f"  • [bold]{skill.name}[/bold] - {skill.description}")

        self.console.print(f"\n[dim]Total: {len(skills)} skills[/dim]\n")

    async def _update_skills(self):
        """更新技能"""
        self.console.print("[dim]Updating skills...[/dim]")

        results = self.skill_manager.update_all()

        self.console.print(f"[green]✓ Updated: {results['success']}[/green]")
        if results['failed'] > 0:
            self.console.print(f"[red]✗ Failed: {results['failed']}[/red]")
        if results['skipped'] > 0:
            self.console.print(f"[dim]⊘ Skipped: {results['skipped']}[/dim]")

        # 重新扫描和注册技能
        await self._initialize_skills()

    def _show_history(self):
        """显示会话历史"""
        if not self.session_context.messages:
            self.console.print("[dim]No history yet[/dim]")
            return

        self.console.print(f"\n[bold]Session History[/bold] ({len(self.session_context.messages)} messages)\n")

        for i, msg in enumerate(self.session_context.messages, 1):
            role = msg['role']
            content = msg['content'][:100] + '...' if len(msg['content']) > 100 else msg['content']

            if role == 'user':
                self.console.print(f"  [blue]{i}. You:[/blue] {content}")
            else:
                self.console.print(f"  [green]{i}. DeepSeek:[/green] {content}")

        self.console.print("")
