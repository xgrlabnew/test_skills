# DeepSeek Skills 控制台程序

> 基于 Claude Code 最佳实践的 Agent Loop 架构

一个基于 DeepSeek 大模型的智能控制台程序，采用 Claude Code 的 Agent Loop 架构，支持从 GitHub 下载和管理 Claude Skills，DeepSeek 自主决策何时调用技能。

## 特性

- 🧠 **Agent Loop 架构**: 采用 Claude Code 的核心设计理念
- 🤖 **智能决策**: DeepSeek 自主决定何时调用技能（无需意图识别器）
- 🛠️ **技能管理**: 从 GitHub 自动下载和更新 Claude Skills
- 💬 **自然交互**: 通过自然语言与 DeepSeek 交互
- 📦 **丰富的技能库**: 内置 100+ 官方和社区技能
- 🔄 **Function Calling**: 原生支持工具调用

## 架构亮点

**为什么不需要"意图识别器"？**

传统方案使用独立的意图识别层，而本项目采用 Claude Code 的 Agent Loop 架构：

```
传统方案：
用户输入 → 意图识别器 → 路由 → 执行
         (可能误判)

Agent Loop 方案（本项目）：
用户输入 → DeepSeek（带完整系统提示词）→ 自主决策
         (理解上下文，智能选择)
```

**DeepSeek 如何决策？**

1. **写排序算法** → DeepSeek 直接回答（不需要技能）
2. **检查代码质量** → DeepSeek 调用 `ln-620-codebase-auditor`
3. **审计代码并生成文档** → DeepSeek 并行调用多个技能
4. **分析这个 PDF** → DeepSeek 调用 `pdf` 技能，然后总结内容

## 已安装技能

### 官方技能 (anthropics/skills)
- docx - Word 文档处理
- pdf - PDF 文档操作
- pptx - PowerPoint 演示文稿
- xlsx - Excel 电子表格
- algorithmic-art - 生成艺术
- canvas-design - 视觉设计
- frontend-design - 前端设计指南
- mcp-builder - MCP 服务器构建
- webapp-testing - Web 应用测试
- 更多...

### 社区技能 (levnikolaevich/claude-code-skills - 84个技能)
**文档处理 (13)**
- ln-100-documents-pipeline - 完整文档生成管道
- ln-110-project-docs-coordinator - 项目文档协调器
- ln-111-root-docs-creator - 根文档创建器
- ln-120-reference-docs-creator - 参考文档创建器
- ln-140-test-docs-creator - 测试文档创建器
- ln-150-presentation-creator - 演示文稿创建器

**规划 (6)**
- ln-200-scope-decomposer - 范围分解器
- ln-210-epic-coordinator - Epic 协调器
- ln-220-story-coordinator - Story 协调器
- ln-230-story-prioritizer - Story 优先级排序

**执行 (5)**
- ln-400-story-executor - Story 执行器
- ln-401-task-executor - Task 执行器
- ln-402-task-reviewer - Task 审查器
- ln-404-test-executor - 测试执行器

**审计 (18)**
- ln-600-docs-auditor - 文档审计
- ln-610-code-comments-auditor - 代码注释审计
- ln-620-codebase-auditor - 代码库审计
- ln-621-security-auditor - 安全审计
- ln-622-build-auditor - 构建审计
- ln-623-architecture-auditor - 架构审计
- ln-624-code-quality-auditor - 代码质量审计
- ln-630-test-auditor - 测试审计

**项目初始化 (28)**
- ln-700-project-bootstrap - 项目引导
- ln-730-devops-setup - DevOps 设置
- ln-740-quality-setup - 质量工具设置
- ln-760-security-setup - 安全设置

### 社区技能 (obra/superpowers - 20+技能)
- brainstorm - 头脑风暴
- write-plan - 编写计划
- execute-plan - 执行计划
- 更多...

## 安装

### 环境要求
- Python 3.10+
- pip

### 步骤

1. 克隆或下载项目
```bash
cd test_sk
```

2. 创建虚拟环境
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

3. 安装依赖
```bash
pip install -r requirements.txt
```

4. 配置环境变量
```bash
cp .env.example .env
```

编辑 `.env` 文件，设置你的 DeepSeek API Key:
```bash
DEEPSEEK_API_KEY=your_actual_api_key_here
```

5. 初始化技能库 (可选，已预装)
```bash
./scripts/install_skills.sh
```

## 使用

### 启动程序

```bash
python src/main.py
```

### 交互示例

```bash
Welcome to DeepSeek Skills Console v2.0
Powered by Agent Loop Architecture (Claude Code style)

# 示例 1: 简单对话（不调用技能）
[You]> 写一个快速排序算法

[DeepSeek]:
当然！这是 Python 的快速排序实现：
```python
def quicksort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quicksort(left) + middle + quicksort(right)
```

# 示例 2: DeepSeek 自动调用技能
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

**官方文档技能**
- pdf: PDF 文档处理
- docx: Word 文档处理
- xlsx: Excel 电子表格
...

**文档处理 (13)**
- ln-100-documents-pipeline: 完整文档生成管道
- ln-110-project-docs-coordinator: 项目文档协调器
...

**代码审计 (18)**
- ln-620-codebase-auditor: 代码库综合审计
- ln-621-security-auditor: 安全审计
...

# 示例 4: 组合技能
[You]> 审计代码并生成文档

[DeepSeek]:
我将同时进行代码审计和文档生成...

[并行调用 ln-620-codebase-auditor 和 ln-100-documents-pipeline]

完成！以下是审计结果和生成的文档...
✓ 文档生成完成

# 其他命令
[You]> 帮助
[You]> 更新技能
[You]> 退出
```

### 支持的指令模式

**Agent Loop 架构的优势：无需记忆复杂的指令模式！**

| 用户输入 | DeepSeek 决策 |
|---------|-------------|
| `你有什么技能？` | 直接列出技能 |
| `帮我检查代码` | 自动调用 `ln-620-codebase-auditor` |
| `写个排序` | 直接回答（不调用技能） |
| `审计代码并生成文档` | 并行调用多个技能 |
| `分析这个 PDF` | 调用 `pdf` 技能然后总结 |
| `用审计工具检查` | 调用 `ln-620-codebase-auditor` |

**无需记忆固定格式，自然对话即可！**

## 项目结构

```
test_sk/
├── docs/                   # 文档
│   ├── design.md          # 系统设计文档 (Agent Loop 架构)
│   └── project-structure.md
├── src/                   # 源代码
│   ├── cli/              # 控制台交互
│   ├── core/             # Agent Loop 核心
│   │   ├── agent_loop.py      # Agent 循环控制器
│   │   └── prompt_builder.py  # 系统提示词构建
│   ├── llm/              # DeepSeek 客户端
│   │   ├── deepseek.py         # API 客户端
│   │   └── tool_converter.py   # 技能转 Tool
│   ├── skills_engine/    # 技能管理引擎
│   └── utils/            # 工具模块
├── skills/               # 本地技能存储
│   ├── official/         # 官方技能
│   └── community/        # 社区技能
├── data/                 # 数据目录
├── logs/                 # 日志目录
├── tests/                # 测试
├── config.yaml           # 配置文件
├── requirements.txt      # 依赖列表
└── README.md
```

详细的项目结构说明请查看 [docs/project-structure.md](docs/project-structure.md)。

## 配置

### 环境变量 (.env)
- `DEEPSEEK_API_KEY`: DeepSeek API 密钥 (必需)
- `DEEPSEEK_BASE_URL`: API 基础 URL (默认: https://api.deepseek.com)
- `DEEPSEEK_MODEL`: 模型名称 (默认: deepseek-chat)
- `SKILLS_DIR`: 技能存储目录 (默认: ./skills)
- `LOG_LEVEL`: 日志级别 (默认: INFO)

### 应用配置 (config.yaml)
可以配置技能源、LLM 参数、会话设置等。详见配置文件中的注释。

## 开发

### 运行测试
```bash
pytest
```

### 代码格式化
```bash
black src/
```

### 类型检查
```bash
mypy src/
```

## 相关资源

### GitHub 仓库
- [anthropics/skills](https://github.com/anthropics/skills) - 官方技能库
- [levnikolaevich/claude-code-skills](https://github.com/levnikolaevich/claude-code-skills) - 生产就绪的工作流技能
- [obra/superpowers](https://github.com/obra/superpowers) - 核心技能库
- [travisvn/awesome-claude-skills](https://github.com/travisvn/awesome-claude-skills) - 精选技能列表
- [anthropics/claude-agent-sdk-python](https://github.com/anthropics/claude-agent-sdk-python) - Claude Agent SDK

### 官方文档
- [Claude Skills 官方文档](https://docs.anthropic.com/)
- [DeepSeek API 文档](https://platform.deepseek.com/docs)

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

---

*Created with ❤️ using DeepSeek*
