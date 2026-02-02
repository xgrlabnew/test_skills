# 项目目录结构详解

## 完整目录树

```
test_sk/
│
├── docs/                           # 📚 文档目录
│   ├── design.md                   #    系统设计文档
│   ├── project-structure.md        #    目录结构说明 (本文件)
│   └── api-reference.md            #    API 参考文档 (待创建)
│
├── src/                            # 💻 源代码目录
│   ├── __init__.py
│   ├── main.py                     #    程序入口点
│   │                                #    - 初始化配置
│   │                                #    - 启动控制台界面
│   │                                #    - 处理命令行参数
│   │
│   ├── config.py                   #    配置管理模块
│   │                                #    - 加载环境变量
│   │                                #    - 读取 YAML 配置
│   │                                #    - 配置验证
│   │
│   ├── cli/                        #    🖥️  控制台交互层
│   │   ├── __init__.py
│   │   ├── console.py              #       主控制台界面
│   │   │                            #       - 命令循环
│   │   │                            #       - 用户输入接收
│   │   │                            #       - 输出显示
│   │   ├── parser.py               #       输入解析器
│   │   │                            #       - 用户输入解析
│   │   │                            #       - 命令识别
│   │   │                            #       - 参数提取
│   │   └── formatter.py            #       输出格式化
│   │                                #       - 结果格式化
│   │                                #       - 表格/列表渲染
│   │                                #       - 语法高亮
│   │
│   ├── core/                       #    🎯 Agent Loop 核心
│   │   ├── __init__.py
│   │   ├── agent_loop.py           #       Agent 循环控制器
│   │   │                            #       - 核心 Agent 循环逻辑
│   │   │                            #       - DeepSeek 自主决策
│   │   │                            #       - 工具调用协调
│   │   │                            #       - 迭代控制
│   │   └── prompt_builder.py       #       系统提示词构建器
│   │                                #       - 动态生成系统提示词
│   │                                #       - 技能描述组织
│   │                                #       - 分类管理
│   │
│   ├── llm/                        #    🤖 DeepSeek 客户端
│   │   ├── __init__.py
│   │   ├── deepseek.py             #       DeepSeek API 客户端
│   │   │                            #       - API 请求封装
│   │   │                            #       - Function Calling 支持
│   │   │                            #       - 流式响应处理
│   │   ├── tool_converter.py       #       技能转 Tool 转换器
│   │   │                            #       - 技能元数据转 Tool 格式
│   │   │                            #       - OpenAI Function Schema
│   │   └── messages.py             #       消息处理器
│   │                                #       - 消息格式转换
│   │                                #       - Token 计算
│   │
│   ├── skills_engine/              #    🛠️  技能管理引擎
│   │   ├── __init__.py
│   │   ├── manager.py              #       技能管理器 (总控)
│   │   │                            #       - 技能生命周期管理
│   │   │                            #       - 批量操作
│   │   ├── fetcher.py              #       GitHub 技能获取器
│   │   │                            #       - 仓库克隆
│   │   │                            #       - 更新检查
│   │   │                            #       - 版本管理
│   │   ├── installer.py            #       技能安装器
│   │   │                            #       - 依赖检查
│   │   │                            #       - 文件解压
│   │   │                            #       - 安装验证
│   │   ├── registry.py             #       技能注册表
│   │   │                            #       - 元数据存储
│   │   │                            #       - 索引维护
│   │   │                            #       - 搜索功能
│   │   ├── loader.py               #       技能加载器
│   │   │                            #       - SKILL.md 解析
│   │   │                            #       - 资源加载
│   │   │                            #       - 验证检查
│   │   └── executor.py             #       技能执行器
│   │                                #       - 技能执行逻辑
│   │                                #       - 结果处理
│   │                                #       - 错误处理
│   │
│   └── utils/                      #    🔧 工具模块
│       ├── __init__.py
│       ├── helpers.py              #       辅助函数
│       │                            #       - 字符串处理
│       │                            #       - 时间格式化
│       │                            #       - 文件操作
│       ├── logger.py               #       日志配置
│       │                            #       - 日志格式
│       │                            #       - 文件/控制台输出
│       └── validators.py           #       验证器
│                                   #       - 参数验证
│                                   #       - 数据校验
│
├── skills/                         # 📦 本地技能存储
│   ├── official/                   #    官方技能 (anthropics/skills)
│   │   ├── docx/
│   │   ├── pdf/
│   │   ├── pptx/
│   │   ├── xlsx/
│   │   └── ...
│   │
│   ├── community/                  #    社区技能
│   │   ├── levnikolaevich/         #       levnikolaevich 的技能集
│   │   │   ├── ln-100-documents-pipeline/
│   │   │   ├── ln-200-scope-decomposer/
│   │   │   └── ... (84 个技能)
│   │   │
│   │   └── obra/                   #       obra superpowers
│   │       ├── brainstorm/
│   │       ├── write-plan/
│   │       └── ... (20+ 个技能)
│   │
│   └── custom/                     #    自定义技能
│       └── .gitkeep
│
├── data/                           # 💾 数据目录
│   ├── registry.json               #    技能注册表数据库
│   ├── sessions/                   #    会话历史存储
│   │   ├── session_20250201_143022.json
│   │   └── ...
│   └── cache/                      #    缓存目录
│       └── .gitkeep
│
├── logs/                           # 📝 日志目录
│   ├── app.log                     #    应用日志
│   ├── error.log                   #    错误日志
│   └── debug.log                   #    调试日志
│
├── tests/                          # 🧪 测试目录
│   ├── __init__.py
│   ├── conftest.py                 #    pytest 配置
│   ├── test_core.py                #    核心模块测试
│   ├── test_skills.py              #    技能管理测试
│   ├── test_llm.py                 #    LLM 客户端测试
│   ├── test_cli.py                 #    CLI 测试
│   └── fixtures/                   #    测试固件
│       ├── test_skills/
│       └── test_data/
│
├── scripts/                        # 📜 脚本目录
│   ├── setup.sh                    #    初始化脚本
│   ├── install_skills.sh           #    批量安装技能
│   └── update_skills.sh            #    批量更新技能
│
├── .env.example                    #    环境变量示例
├── .env                            #    环境变量 (不提交到 Git)
├── .gitignore                      #    Git 忽略配置
├── config.yaml                     #    应用配置文件
├── requirements.txt                #    Python 依赖
├── pyproject.toml                  #    项目配置
├── README.md                       #    项目说明
└── LICENSE                         #    许可证
```

---

## 关键文件说明

### 1. 入口文件: `src/main.py`

```python
#!/usr/bin/env python3
"""
DeepSeek Skills 控制台程序入口
"""

import asyncio
from src.config import Config
from src.cli.console import ConsoleInterface
from src.core.controller import CoreController


async def main():
    # 加载配置
    config = Config.load()

    # 初始化控制器
    controller = CoreController(config)

    # 启动控制台
    console = ConsoleInterface(controller)
    await console.run()


if __name__ == "__main__":
    asyncio.run(main())
```

### 2. 配置文件: `config.yaml`

```yaml
app:
  name: "DeepSeek Skills Console"
  version: "1.0.0"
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

llm:
  provider: "deepseek"
  model: "deepseek-chat"
  temperature: 0.7
  max_tokens: 4096
  timeout: 60

session:
  max_history: 50
  timeout: 1800
  persist: true

logging:
  level: "INFO"
  file: "logs/app.log"
  rotation: "1 day"
  retention: "30 days"
```

### 3. 依赖文件: `requirements.txt`

```txt
# 核心
anthropic>=0.40.0
pyyaml>=6.0
python-dotenv>=1.0.0

# HTTP 客户端
httpx>=0.27.0
aiohttp>=3.9.0

# Git 操作
gitpython>=3.1.40

# CLI
rich>=13.7.0
prompt-toolkit>=3.0.40

# 数据处理
pydantic>=2.5.0

# 测试
pytest>=7.4.0
pytest-asyncio>=0.21.0
pytest-cov>=4.1.0
```

### 4. Git 忽略: `.gitignore`

```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
*.egg-info/
dist/
build/

# 环境
.env
.venv/
venv/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# 数据
data/sessions/*
data/cache/*
!data/sessions/.gitkeep

# 日志
logs/*
*.log

# 技能 (下载的)
skills/community/*
skills/official/*
!skills/*/.gitkeep

# 系统文件
.DS_Store
Thumbs.db
```

---

## 技能目录结构规范

每个技能遵循以下结构：

```
skill-name/
├── SKILL.md           # 必须: 技能主文件
├── skill.yaml         # 可选: 技能元数据
├── scripts/           # 可选: 可执行脚本
│   └── *.py
├── resources/         # 可选: 资源文件
│   └── ...
└── tests/             # 可选: 技能测试
    └── ...
```

### SKILL.md 格式

```markdown
---
name: skill-name
description: Brief description for discovery
category: development
version: 1.0.0
author: Author Name
---

# Skill Name

Detailed instructions for Claude.

## Usage
How to use this skill...

## Examples
Example usage...
```

---

## 开发工作流

### 1. 初始化项目

```bash
# 克隆项目 (如果已有)
cd test_sk

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 复制环境变量
cp .env.example .env
# 编辑 .env 设置 API Key

# 初始化目录
mkdir -p data/{sessions,cache} logs skills/{official,community,custom}
```

### 2. 运行程序

```bash
# 开发模式
python src/main.py

# 或使用 Python 模块方式
python -m src.main
```

### 3. 运行测试

```bash
# 所有测试
pytest

# 单个模块
pytest tests/test_core.py

# 带覆盖率
pytest --cov=src --cov-report=html
```

### 4. 安装技能

```bash
# 使用脚本批量安装
./scripts/install_skills.sh

# 或在程序内
[You]> 安装 anthropics/skills 技能
```

---

*文档版本: 1.0*
*创建时间: 2026-02-01*
