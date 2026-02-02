# DeepSeek Skills 控制台程序设计文档 v2.0

> 基于 Claude Code 最佳实践的 Agent Loop 架构

## 1. 项目概述

### 1.1 项目目标
构建一个基于 DeepSeek 大模型的智能控制台程序，采用 Claude Code 的 Agent Loop 架构，支持：
- 从 GitHub 下载和管理 Claude Skills
- 通过自然语言与 DeepSeek 交互
- DeepSeek 自主决策何时调用技能
- 灵活的工具调用和任务执行

### 1.2 设计理念
**不使用传统的"意图识别器"，而是让 LLM 通过精心设计的系统提示词自主决策**

这是 Claude Code 的核心设计原理：
- 没有独立的意图分类层
- 系统提示词包含所有工具的详细描述
- LLM 基于上下文自主选择合适的工具
- 通过 Agent Loop 持续推理直到任务完成

### 1.3 技术栈
- **大模型**: DeepSeek API (支持 Function Calling)
- **编程语言**: Python 3.10+
- **架构模式**: Agent Loop (Claude Code 风格)
- **技能管理**: GitHub API + 本地文件系统

---

## 2. 系统架构

### 2.1 整体架构图 (Claude Code 风格)

```
┌─────────────────────────────────────────────────────────────┐
│                      控制台交互层                             │
│              (用户输入、结果展示、会话管理)                     │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│                 Agent Loop (核心)                            │
│  ┌────────────────────────────────────────────────────┐     │
│  │  System Prompt (24k+ tokens)                       │     │
│  │  • 所有技能的详细描述 (name, description, usage)    │     │
│  │  • 工作原则和决策指南                               │     │
│  │  • 使用场景示例                                     │     │
│  └────────────────────────────────────────────────────┘     │
│                                                             │
│  用户输入 → DeepSeek → 自主决策：                             │
│    • 直接回答 (不需要技能)                                   │
│    • 调用技能 A                                             │
│    • 并行调用技能 A + B                                      │
│    • 先调用技能再用结果回答                                  │
│                                                             │
│  Agent Loop 持续运行直到任务完成                             │
└────────┬──────────────────────────────┬─────────────────────┘
         │                              │
    ┌────▼────────┐           ┌────────▼────────┐
    │Skill Manager│           │ Skill Executor  │
    │ (技能管理)   │           │  (技能执行)      │
    └─────────────┘           └─────────────────┘
         │
    ┌────▼────────────┐
    │  Skills Storage │
    │ (本地技能仓库)   │
    └─────────────────┘
```

### 2.2 Agent Loop 工作原理

```python
# 伪代码展示核心流程
class AgentLoop:
    async def process(self, user_input: str):
        messages = [{"role": "user", "content": user_input}]
        tools = self.get_all_skills_as_tools()

        # DeepSeek 自主决策
        response = await deepseek.chat(
            messages=messages,
            system_prompt=self.system_prompt,  # 包含所有技能描述
            tools=tools
        )

        # Agent Loop: 持续处理直到任务完成
        while response.stop_reason == "tool_use":
            # 执行工具调用
            for tool_call in response.tool_calls:
                result = await self.execute_tool(tool_call)
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })

            # 继续推理
            response = await deepseek.chat(
                messages=messages,
                tools=tools
            )

        return response.content
```

### 2.3 模块划分

#### 2.3.1 控制台交互层 (CLI Layer)
- **职责**: 用户交互、输入输出、会话管理
- **组件**:
  - `ConsoleInterface`: 主控制台界面
  - `SessionManager`: 会话历史管理

#### 2.3.2 Agent Loop (核心)
- **职责**: 核心 Agent 循环逻辑
- **组件**:
  - `AgentLoop`: Agent 循环控制器
  - `PromptBuilder`: 系统提示词构建器

#### 2.3.3 DeepSeek 客户端
- **职责**: 与 DeepSeek API 通信
- **组件**:
  - `DeepSeekClient`: API 封装
  - `ToolConverter`: 技能转 Tool 格式

#### 2.3.4 技能引擎 (Skills Engine)
- **职责**: 技能的下载、加载、执行
- **组件**:
  - `SkillManager`: 技能管理器
  - `SkillFetcher`: GitHub 获取器
  - `SkillRegistry`: 技能注册表
  - `SkillLoader`: 技能加载器
  - `SkillExecutor`: 技能执行器

---

## 3. 核心功能设计

### 3.1 技能来源配置

支持的 GitHub Skills 仓库：

| 仓库名 | URL | 说明 |
|--------|-----|------|
| anthropics/skills | https://github.com/anthropics/skills | 官方技能库 (18+技能) |
| levnikolaevich/claude-code-skills | https://github.com/levnikolaevich/claude-code-skills | 生产就绪工作流 (84个技能) |
| obra/superpowers | https://github.com/obra/superpowers | 核心技能库 (20+技能) |

### 3.2 系统提示词设计

系统提示词是整个架构的核心，包含：

```markdown
# DeepSeek Skills Agent

你是一个智能助手，拥有丰富的技能来帮助用户完成任务。

## 你的工具箱

### 文档处理技能

**ln-100-documents-pipeline** (完整文档生成管道)
- 描述：一键生成项目的完整文档套件
- 使用场景：当用户要求生成、创建、完善项目文档时
- 参数：{"task": "文档生成任务描述"}

**ln-110-project-docs-coordinator** (项目文档协调器)
- 描述：协调生成各类项目文档
- 使用场景：需要特定类型的项目文档时
- 参数：{"task": "协调任务描述"}

### 代码审计技能

**ln-620-codebase-auditor** (代码库综合审计)
- 描述：对代码库进行全面审计，包括安全、架构、质量等多个维度
- 使用场景：当用户要求检查、审计、分析代码质量、安全性时
- 参数：{"task": "审计任务描述"}

**ln-621-security-auditor** (安全审计)
- 描述：专门审计代码安全问题
- 使用场景：用户明确提到安全、漏洞、渗透测试时
- 参数：{"task": "安全审计任务"}

### 官方文档技能

**pdf** (PDF 处理)
- 描述：PDF 文档的读取、创建、合并、拆分
- 使用场景：处理 PDF 文件时
- 参数：{"task": "PDF 操作描述"}

**docx** (Word 处理)
- 描述：Word 文档的创建、编辑、格式化
- 使用场景：处理 Word 文档时
- 参数：{"task": "Word 操作描述"}

## 工作原则

1. **理解用户意图**：仔细分析用户真正想要什么
2. **选择合适的工具**：基于用户需求选择最匹配的技能
3. **不要过度使用**：
   - 简单问题直接回答（如"写个排序算法"）
   - 明确不需要技能时不要调用
4. **可以组合工具**：复杂任务可以调用多个技能
5. **遵循技能指令**：调用技能时，严格按照技能的 SKILL.md 指导

## 决策示例

- "你有什么技能？" → 直接列出所有技能
- "帮我检查代码质量" → 调用 ln-620-codebase-auditor
- "写一个冒泡排序" → 直接编写代码（不调用技能）
- "用审计工具检查一下安全性" → 调用 ln-621-security-auditor
- "帮我生成项目文档" → 调用 ln-100-documents-pipeline
- "这个 PDF 的内容是什么？" → 调用 pdf 技能
```

### 3.3 用户交互流程

#### 场景 1: 简单对话（不调用技能）
```
用户: "写一个快速排序算法"
  ↓
DeepSeek 分析: 这是简单的编程任务，不需要特殊技能
  ↓
DeepSeek 直接输出: Python 快速排序代码
```

#### 场景 2: 调用单个技能
```
用户: "帮我检查一下代码质量"
  ↓
DeepSeek 分析: 需要代码审计技能
  ↓
DeepSeek 输出: tool_use {"name": "ln-620-codebase-auditor", "input": {"task": "检查代码质量"}}
  ↓
执行技能，返回结果
  ↓
DeepSeek 基于结果生成最终回答
```

#### 场景 3: 并行调用多个技能
```
用户: "帮我审计代码并生成文档"
  ↓
DeepSeek 分析: 需要同时审计和生成文档
  ↓
DeepSeek 输出: tool_use [
  {"name": "ln-620-codebase-auditor", ...},
  {"name": "ln-100-documents-pipeline", ...}
]
  ↓
并行执行两个技能
  ↓
DeepSeek 整合结果，生成最终回答
```

#### 场景 4: 技能结果再处理
```
用户: "分析这个 PDF 并总结关键信息"
  ↓
DeepSeek: 调用 pdf 技能提取内容
  ↓
获得 PDF 文本内容
  ↓
DeepSeek: 基于文本内容生成总结
```

---

## 4. 数据结构设计

### 4.1 Skill 元数据
```python
@dataclass
class SkillMetadata:
    """技能元数据"""
    name: str                    # 技能名称 (如 "ln-620-codebase-auditor")
    description: str             # 技能描述
    usage_hint: str              # 使用场景提示
    category: str                # 分类
    local_path: str              # 本地路径
    skill_file: str              # SKILL.md 路径
    version: str = ""            # 版本
    installed_at: datetime = field(default_factory=datetime.now)
```

### 4.2 Tool 定义 (DeepSeek Function Calling 格式)
```python
@dataclass
class ToolDefinition:
    """Tool 定义 (Function Calling 格式)"""
    type: str = "function"
    function: FunctionSchema

@dataclass
class FunctionSchema:
    """函数 Schema"""
    name: str                    # 技能名称
    description: str             # 技能描述 + 使用场景
    parameters: ParameterSchema

@dataclass
class ParameterSchema:
    """参数 Schema"""
    type: str = "object"
    properties: dict = field(default_factory=lambda: {
        "task": {
            "type": "string",
            "description": "具体的任务描述"
        }
    })
    required: List[str] = field(default_factory=lambda: ["task"])
```

### 4.3 Session 上下文
```python
@dataclass
class SessionContext:
    """会话上下文"""
    session_id: str
    messages: List[Dict]         # 消息历史
    created_at: datetime
    last_activity: datetime
```

---

## 5. 目录结构

```
test_sk/
├── docs/
│   ├── design.md               # 系统设计文档 (本文件)
│   └── project-structure.md    # 目录结构说明
├── src/
│   ├── __init__.py
│   ├── main.py                 # 程序入口
│   ├── config.py               # 配置管理
│   ├── cli/
│   │   ├── __init__.py
│   │   ├── console.py          # 控制台界面
│   │   └── session.py          # 会话管理
│   ├── core/
│   │   ├── __init__.py
│   │   ├── agent_loop.py       # Agent 循环 (核心)
│   │   └── prompt_builder.py   # 系统提示词构建
│   ├── llm/
│   │   ├── __init__.py
│   │   ├── deepseek.py         # DeepSeek 客户端
│   │   ├── tool_converter.py   # 技能转 Tool
│   │   └── messages.py         # 消息处理
│   ├── skills_engine/
│   │   ├── __init__.py
│   │   ├── manager.py          # 技能管理器
│   │   ├── fetcher.py          # GitHub 获取器
│   │   ├── registry.py         # 技能注册表
│   │   ├── loader.py           # 技能加载器
│   │   └── executor.py         # 技能执行器
│   └── utils/
│       ├── __init__.py
│       └── helpers.py
├── skills/                     # 本地技能存储
│   ├── official/
│   ├── community/
│   └── custom/
├── data/
│   ├── registry.json
│   └── sessions/
├── logs/
├── tests/
├── config.yaml
├── requirements.txt
└── README.md
```

---

## 6. 关键实现细节

### 6.1 Agent Loop 实现

```python
import anthropic
from typing import List, Dict

class AgentLoop:
    """Claude Code 风格的 Agent 循环"""

    def __init__(self, deepseek_client, skill_registry):
        self.client = deepseek_client
        self.skill_registry = skill_registry
        self.prompt_builder = PromptBuilder(skill_registry)
        self.tool_converter = ToolConverter()

    async def run(self, user_input: str, session: SessionContext) -> str:
        """运行 Agent 循环"""

        # 构建消息历史
        messages = session.messages + [
            {"role": "user", "content": user_input}
        ]

        # 获取系统提示词
        system_prompt = self.prompt_builder.build()

        # 获取所有 tools
        tools = self.tool_converter.convert_all(
            self.skill_registry.list_all()
        )

        # DeepSeek 自主决策
        response = await self.client.chat(
            messages=messages,
            system_prompt=system_prompt,
            tools=tools,
            temperature=0.7
        )

        # Agent Loop: 持续处理直到没有 tool_use
        max_iterations = 10
        iteration = 0

        while response.stop_reason == "tool_use" and iteration < max_iterations:
            iteration += 1

            # 处理所有工具调用
            for tool_call in response.tool_calls:
                result = await self._execute_tool(tool_call)
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })

            # 继续对话
            response = await self.client.chat(
                messages=messages,
                system_prompt=system_prompt,
                tools=tools
            )

        return response.content

    async def _execute_tool(self, tool_call):
        """执行工具调用"""
        skill_name = tool_call.function.name
        task = tool_call.function.arguments.get("task", "")

        # 加载并执行技能
        skill = await self.skill_registry.load(skill_name)
        executor = SkillExecutor(self.client)

        result = await executor.execute(skill, task)
        return result
```

### 6.2 系统提示词构建器

```python
class PromptBuilder:
    """系统提示词构建器"""

    def __init__(self, skill_registry):
        self.skill_registry = skill_registry

    def build(self) -> str:
        """构建系统提示词"""

        # 获取所有技能
        skills = self.skill_registry.list_all()

        # 按分类组织
        by_category = self._group_by_category(skills)

        prompt = """# DeepSeek Skills Agent

你是一个智能助手，拥有丰富的技能来帮助用户完成任务。

## 你的工具箱

"""

        # 为每个分类生成提示
        for category, skills_list in by_category.items():
            prompt += f"\n### {category}\n\n"
            for skill in skills_list:
                prompt += f"""
**{skill.name}**
- 描述：{skill.description}
- 使用场景：{skill.usage_hint}
- 参数：{{"task": "任务描述"}}
"""

        prompt += """
## 工作原则

1. **理解用户意图**：仔细分析用户真正想要什么
2. **选择合适的工具**：基于用户需求选择最匹配的技能
3. **不要过度使用**：简单问题直接回答，不需要调用技能
4. **可以组合工具**：复杂任务可以调用多个技能
5. **遵循技能指令**：调用技能时，严格按照技能的 SKILL.md 指导

## 决策示例

- "你有什么技能？" → 直接列出所有技能
- "帮我检查代码质量" → 调用 ln-620-codebase-auditor
- "写一个冒泡排序" → 直接编写代码（不调用技能）
- "用审计工具检查一下" → 调用 ln-620-codebase-auditor
- "帮我生成项目文档" → 调用 ln-100-documents-pipeline
"""

        return prompt

    def _group_by_category(self, skills: List[SkillMetadata]) -> Dict[str, List]:
        """按分类组织技能"""
        groups = {}
        for skill in skills:
            if skill.category not in groups:
                groups[skill.category] = []
            groups[skill.category].append(skill)
        return groups
```

### 6.3 DeepSeek 客户端

```python
import anthropic

class DeepSeekClient:
    """DeepSeek API 客户端"""

    def __init__(self, api_key: str, base_url: str = "https://api.deepseek.com"):
        self.client = anthropic.Anthropic(
            api_key=api_key,
            base_url=base_url
        )

    async def chat(
        self,
        messages: List[Dict],
        system_prompt: str = None,
        tools: List[Dict] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> Message:
        """发送聊天请求"""

        kwargs = {
            "model": "deepseek-chat",
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": messages
        }

        if system_prompt:
            kwargs["system"] = system_prompt

        if tools:
            kwargs["tools"] = tools

        response = self.client.messages.create(**kwargs)
        return Message.from_api_response(response)
```

---

## 7. 配置管理

### 7.1 应用配置 (config.yaml)

```yaml
app:
  name: "DeepSeek Skills Console"
  version: "2.0.0"
  debug: false

skills:
  sources:
    - name: "official"
      repo: "anthropics/skills"
      branch: "main"
      local_dir: "skills/official"

    - name: "levnikolaevich"
      repo: "levnikolaevich/claude-code-skills"
      branch: "main"
      local_dir: "skills/community/levnikolaevich"

    - name: "superpowers"
      repo: "obra/superpowers"
      branch: "main"
      local_dir: "skills/community/obra"

  auto_update: true
  update_interval: 86400

agent:
  max_iterations: 10          # Agent Loop 最大迭代次数
  temperature: 0.7            # 默认温度
  max_tokens: 4096

session:
  max_history: 50
  timeout: 1800
  persist: true

logging:
  level: "INFO"
  file: "logs/app.log"
```

### 7.2 环境变量 (.env)

```bash
DEEPSEEK_API_KEY=your_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
SKILLS_DIR=./skills
LOG_LEVEL=INFO
```

---

## 8. 使用示例

### 8.1 启动程序

```bash
python src/main.py
```

### 8.2 交互示例

```bash
Welcome to DeepSeek Skills Console v2.0
Powered by Agent Loop Architecture

# 示例 1: 简单对话
[You]> 写一个快速排序算法

[DeepSeek]:
当然！这是 Python 的快速排序实现：
```python
def quicksort(arr):
    if len(arr) <= 1:
        return arr
    ...
```

# 示例 2: 自动调用技能
[You]> 帮我检查一下代码质量

[DeepSeek]:
我将使用代码审计技能来检查您的代码质量...

[调用 ln-620-codebase-auditor]

审计完成！发现以下问题：
1. 3 个复杂度过高的函数
2. 2 处潜在的安全问题
...

# 示例 3: 技能查询
[You]> 你有什么技能？

[DeepSeek]:
我有以下技能可用：

**文档处理 (13)**
- ln-100-documents-pipeline: 完整文档生成管道
...

**代码审计 (18)**
- ln-620-codebase-auditor: 代码库综合审计
- ln-621-security-auditor: 安全审计
...

**官方文档技能**
- pdf: PDF 文档处理
- docx: Word 文档处理
...

# 示例 4: 组合技能
[You]> 审计代码并生成文档

[DeepSeek]:
我将同时进行代码审计和文档生成...

[并行调用 ln-620-codebase-auditor 和 ln-100-documents-pipeline]

完成！以下是审计结果和生成的文档...
```

---

## 9. 与 Claude Code 的对比

| 特性 | Claude Code | 本项目 |
|------|------------|--------|
| **架构** | Agent Loop | Agent Loop ✅ |
| **LLM** | Claude | DeepSeek ✅ |
| **系统提示词** | 24k+ tokens | 动态生成 ✅ |
| **Tool Calling** | 原生支持 | 原生支持 ✅ |
| **技能系统** | Skills | Skills ✅ |
| **MCP 支持** | ✅ | 可扩展 |
| **开源** | ❌ | ✅ |

---

## 10. 扩展性设计

### 10.1 支持自定义技能
用户可以在 `skills/custom/` 目录下创建自己的技能

### 10.2 MCP 服务器集成
未来可以集成 MCP 服务器作为额外的 Tool 源

### 10.3 多模型支持
架构设计允许切换到其他支持 Function Calling 的模型

---

## 11. 实施计划

### Phase 1: 核心框架 (Week 1)
- [x] 项目结构搭建
- [ ] DeepSeek 客户端实现
- [ ] Agent Loop 核心逻辑
- [ ] 系统提示词构建器

### Phase 2: 技能管理 (Week 2)
- [ ] 技能注册表
- [ ] 技能加载器
- [ ] 技能执行器
- [ ] Tool 转换器

### Phase 3: 控制台界面 (Week 3)
- [ ] 控制台交互
- [ ] 会话管理
- [ ] 输出格式化

### Phase 4: 完善和优化 (Week 4)
- [ ] 错误处理
- [ ] 日志系统
- [ ] 单元测试
- [ ] 文档完善

---

## 12. 参考资料

### Claude Code 相关
- [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works)
- [Building agents with the Claude Agent SDK](https://www.anthropic.com/engineering/building-agents-with-the-claude-agent-sdk)
- [Claude Code: Best practices for agentic coding](https://www.anthropic.com/engineering/claude-code-best-practices)
- [Introducing advanced tool use on Claude](https://www.anthropic.com/engineering/advanced-tool-use)

### Cursor 相关
- [Best practices for coding with agents - Cursor](https://cursor.com/blog/agent-best-practices)
- [Let Agents Pick the Best Model - Cursor Forum](https://forum.cursor.com/t/unified-ai-model-orchestration-let-agents-pick-the-best-model-for-each-task-on-agent-mode/141697)

### GitHub 仓库
- [anthropics/claude-agent-sdk-python](https://github.com/anthropics/claude-agent-sdk-python)
- [levnikolaevich/claude-code-skills](https://github.com/levnikolaevich/claude-code-skills)
- [travisvn/awesome-claude-skills](https://github.com/travisvn/awesome-claude-skills)

---

*文档版本: 2.0*
*更新时间: 2026-02-01*
*架构: Agent Loop (Claude Code 风格)*
