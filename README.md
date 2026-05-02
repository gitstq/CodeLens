<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/Status-Beta-yellow.svg" alt="Status">
  <img src="https://img.shields.io/badge/Dependencies-3-lightgrey.svg" alt="Dependencies">
  <img src="https://img.shields.io/badge/Languages-40+-orange.svg" alt="Languages">
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> | <a href="#繁體中文">繁體中文</a> | <a href="#english">English</a>
</p>

---

<a id="简体中文"></a>

<p align="center">
  <h1 align="center">🔍 CodeLens</h1>
  <p align="center"><b>轻量级终端 AI 代码审查工具</b></p>
  <p align="center">
    <i>一行命令，让 AI 成为你的代码审查助手</i>
  </p>
</p>

---

## 🎉 项目介绍

**CodeLens** 是一款轻量级的终端 AI 代码审查 CLI 工具，旨在帮助开发者在命令行中快速获得高质量的代码审查反馈。

它融合了**静态分析**与**大语言模型（LLM）智能审查**两种能力，从代码质量、安全漏洞、性能优化、代码风格四个维度对代码进行全面体检，并支持 Git Diff 增量审查，让你只关注真正需要审查的变更。

### 🤔 为什么选择 CodeLens？

| 对比项 | 传统 Linter | 在线 AI 审查 | **CodeLens** |
|--------|------------|-------------|-------------|
| 运行环境 | 本地 | 云端 | **本地终端** |
| 审查维度 | 单一规则 | 通用建议 | **四维分析 + AI** |
| Git 集成 | 部分支持 | 不支持 | **原生支持** |
| 自定义规则 | 复杂 | 不支持 | **YAML 配置** |
| 依赖数量 | 多 | 无 | **仅 3 个** |
| 数据隐私 | 本地 | 上传云端 | **本地 / 自选模型** |

---

## ✨ 核心特性

- 🔍 **多 LLM 后端支持** — 灵活对接 OpenAI、Anthropic、Ollama，按需选择云端或本地模型
- 🛡️ **四维度静态分析** — 代码质量 / 安全漏洞 / 性能优化 / 代码风格，一次审查全面覆盖
- 📊 **多格式报告输出** — 终端彩色表格 / JSON / Markdown / HTML，适配不同场景
- 🔄 **Git Diff 增量审查** — 仅审查变更代码，精准高效，完美融入开发工作流
- ⚡ **零复杂依赖** — 仅依赖 httpx、rich、pyyaml，安装即用
- 🎯 **自定义 YAML 规则** — 通过配置文件定义团队专属审查规则
- 🌐 **40+ 编程语言** — 自动检测文件类型，覆盖主流编程语言
- 🎨 **Rich 终端体验** — 彩色输出、表格展示、面板布局，终端也能赏心悦目
- 🔧 **灵活配置系统** — YAML 配置文件 + 环境变量 + 命令行参数，三层覆盖

---

## 🚀 快速开始

### 📋 环境要求

- **Python** >= 3.8
- **Git**（可选，用于 Git Diff 审查功能）
- **LLM API Key** 或 **Ollama 本地服务**（至少配置其一）

### 📦 安装

```bash
# 方式一：从 PyPI 安装（推荐）
pip install git+https://github.com/gitstq/CodeLens.git

# 方式二：克隆仓库后本地安装
git clone https://github.com/gitstq/CodeLens.git
cd CodeLens
pip install -e .
```

### ⚙️ 快速配置

```bash
# 查看当前配置
codelens config --show

# 设置 LLM 提供商
codelens config --set provider openai

# 设置 API Key（也可通过环境变量 OPENAI_API_KEY 配置）
codelens config --set openai.api_key sk-your-key-here

# 保存配置到文件
codelens config --set provider openai --save
```

> 💡 **提示**：配置文件默认保存在 `~/.codelens/config.yaml`，你也可以直接编辑该文件。

### 🏃 快速使用

```bash
# 审查单个文件
codelens review main.py

# 审查整个目录
codelens review src/

# 仅审查 Git 变更（未提交的文件）
codelens review . --git-diff

# 仅审查已暂存的变更
codelens review . --git-diff --staged

# 使用 Ollama 本地模型
codelens review src/ --provider ollama --model codellama

# 使用 Anthropic Claude
codelens review src/ --provider anthropic --model claude-sonnet-4-20250514

# 输出 HTML 报告
codelens review src/ --output html --output-file report.html

# 输出 JSON 报告（便于 CI/CD 集成）
codelens review src/ --output json --output-file result.json

# 指定最低严重级别
codelens review src/ --severity warning

# 使用自定义规则文件
codelens review src/ --rules my_rules.yaml
```

---

## 📖 详细使用指南

### 🔧 子命令详解

#### `review` — 代码审查

核心命令，对指定路径的代码进行审查。

```bash
codelens review <path> [选项]
```

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `path` | 文件或目录路径 | （必填） |
| `-p, --provider` | LLM 提供商：`openai` / `anthropic` / `ollama` | `openai` |
| `-m, --model` | 模型名称 | `gpt-4o-mini` |
| `-o, --output` | 输出格式：`terminal` / `json` / `markdown` / `html` | `terminal` |
| `--output-file` | 输出到文件路径 | （终端输出） |
| `--rules` | 自定义规则 YAML 文件路径 | （无） |
| `--diff, --git-diff` | 仅审查 Git 变更 | `false` |
| `--staged` | 仅审查已暂存的变更 | `false` |
| `-s, --severity` | 最低严重级别：`info` / `warning` / `error` / `critical` | `info` |
| `-l, --language` | 指定编程语言（默认自动检测） | （自动检测） |
| `--no-color` | 禁用彩色输出 | `false` |

#### `config` — 配置管理

查看和修改 CodeLens 配置。

```bash
# 显示当前完整配置
codelens config --show

# 设置单个配置项
codelens config --set provider ollama
codelens config --set model deepseek-coder

# 设置并保存
codelens config --set provider anthropic --save

# 设置嵌套配置项
codelens config --set openai.base_url https://your-proxy.com/v1
```

#### `version` — 版本信息

```bash
codelens version
```

### 📝 配置文件说明

配置文件路径：`~/.codelens/config.yaml`

```yaml
# LLM 提供商配置
provider: openai
model: gpt-4o-mini

# 输出配置
output_format: terminal
severity: info
no_color: false

# OpenAI 配置
openai:
  api_key: sk-your-key-here
  base_url: https://api.openai.com/v1

# Anthropic 配置
anthropic:
  api_key: sk-ant-your-key-here
  base_url: https://api.anthropic.com

# Ollama 配置
ollama:
  base_url: http://localhost:11434

# 审查配置
chunk_size: 50
rules_file: null

# 排除配置
exclude_dirs:
  - .git
  - __pycache__
  - node_modules
  - .venv
  - venv
  - dist
  - build

exclude_extensions:
  - .pyc
  - .pyo
  - .exe
  - .dll
  - .so
  - .png
  - .jpg
  - .gif
  - .svg
```

### 🌍 环境变量

所有配置项均可通过环境变量覆盖，优先级：**环境变量 > 命令行参数 > 配置文件 > 默认值**

| 环境变量 | 对应配置项 |
|----------|-----------|
| `CODELENS_PROVIDER` | `provider` |
| `CODELENS_MODEL` | `model` |
| `CODELENS_SEVERITY` | `severity` |
| `OPENAI_API_KEY` | `openai.api_key` |
| `OPENAI_BASE_URL` | `openai.base_url` |
| `ANTHROPIC_API_KEY` | `anthropic.api_key` |
| `ANTHROPIC_BASE_URL` | `anthropic.base_url` |
| `OLLAMA_BASE_URL` | `ollama.base_url` |

### 🎯 自定义规则

通过 YAML 文件定义团队专属审查规则：

```yaml
# my_rules.yaml
rules:
  - name: "禁止使用 print 调试"
    category: "style"
    severity: "warning"
    pattern: "print\\("
    suggestion: "请使用 logging 模块替代 print 语句"

  - name: "禁止硬编码密码"
    category: "security"
    severity: "critical"
    pattern: "(password|passwd|pwd)\\s*=\\s*['\"]"
    suggestion: "请使用环境变量或配置管理工具存储敏感信息"

  - name: "函数复杂度限制"
    category: "quality"
    severity: "warning"
    description: "单个函数不应超过 50 行"
    suggestion: "考虑将复杂函数拆分为多个小函数"
```

使用方式：

```bash
codelens review src/ --rules my_rules.yaml
```

### 📂 典型使用场景

#### 场景一：日常开发代码自查

```bash
# 审查当前修改的文件
codelens review . --git-diff

# 审查已暂存的文件（适合 commit 前检查）
codelens review . --git-diff --staged
```

#### 场景二：项目全面体检

```bash
# 审查整个项目，生成 HTML 报告
codelens review ./src --output html --output-file audit_report.html

# 仅关注严重问题
codelens review ./src --severity error
```

#### 场景三：CI/CD 集成

```bash
# 在 CI 中使用 JSON 输出，便于后续处理
codelens review ./src --output json --output-file report.json --severity warning

# 利用退出码判断：存在 error 或 critical 级别问题时返回 1
codelens review ./src --severity error || echo "审查未通过！"
```

#### 场景四：本地离线审查

```bash
# 启动 Ollama 服务后，使用本地模型
ollama pull codellama
codelens review ./src --provider ollama --model codellama
```

#### 场景五：多语言项目审查

```bash
# 自动检测语言，审查混合项目
codelens review ./project/

# 仅审查特定语言文件
codelens review ./project/ --language python
```

### 🌐 支持的编程语言

CodeLens 自动根据文件扩展名检测编程语言，当前支持：

| 类别 | 语言 |
|------|------|
| **Web 前端** | JavaScript、TypeScript、HTML、CSS、SCSS、Less、Vue、Svelte |
| **后端** | Python、Java、Go、Rust、PHP、Ruby、C#、Kotlin、Scala |
| **系统级** | C、C++、Objective-C、Swift、Dart |
| **脚本** | Shell、PowerShell、Lua、Perl、Groovy |
| **函数式** | Elixir、Erlang、Haskell、OCaml、F# |
| **数据 / 配置** | SQL、YAML、TOML、JSON、XML、Protobuf、HCL |
| **其他** | R、Markdown |

---

## 💡 设计思路与迭代规划

### 🏗️ 设计理念

CodeLens 的设计遵循以下核心原则：

1. **轻量至上** — 仅依赖 3 个库（httpx / rich / pyyaml），避免沉重的依赖树
2. **双引擎驱动** — 静态分析提供即时反馈，LLM 提供深层语义理解，两者互补
3. **渐进式审查** — 从单文件到整个项目，从全量到增量，按需选择审查粒度
4. **隐私优先** — 支持 Ollama 本地模型，代码无需离开你的机器
5. **配置即代码** — YAML 规则文件可纳入版本控制，团队共享审查标准

### 🗺️ 架构概览

```
codelens/
├── cli.py              # CLI 入口，命令行参数解析
├── config.py           # 配置管理（YAML + 环境变量）
├── reviewer.py         # 核心审查引擎
├── git_integration.py  # Git 集成（diff 解析、变更检测）
├── utils.py            # 工具函数（语言检测、文件过滤等）
├── analyzers/          # 静态分析器
│   ├── quality.py      # 代码质量分析
│   ├── security.py     # 安全漏洞检测
│   ├── performance.py  # 性能优化建议
│   └── style.py        # 代码风格检查
├── llm/                # LLM 客户端
│   ├── base.py         # 抽象基类
│   ├── openai_client.py
│   ├── anthropic_client.py
│   └── ollama_client.py
└── reporters/          # 报告生成器
    ├── base.py
    ├── json_reporter.py
    ├── markdown_reporter.py
    └── html_reporter.py
```

### 📅 迭代规划

- [x] v1.0.0 — 核心功能：四维静态分析 + LLM 审查 + 多格式输出 + Git 集成
- [ ] v1.1.0 — 增强 Git 集成：支持 PR/MR 审查、commit 级别审查
- [ ] v1.2.0 — IDE 插件：VS Code / JetBrains 扩展
- [ ] v1.3.0 — 团队协作：审查结果共享、历史对比、趋势分析
- [ ] v2.0.0 — 插件系统：第三方分析器、自定义 LLM 后端接入

---

## 📦 打包与部署指南

### 🏗️ 从源码构建

```bash
# 克隆仓库
git clone https://github.com/gitstq/CodeLens.git
cd CodeLens

# 安装构建依赖
pip install build

# 构建 wheel 和 sdist
python -m build

# 构建产物在 dist/ 目录下
ls dist/
# codelens-1.0.0-py3-none-any.whl
# codelens-1.0.0.tar.gz
```

### 📤 发布到 PyPI

```bash
# 安装 twine
pip install twine

# 上传到 PyPI（需要账号和 API Token）
twine upload dist/*
```

### 🐳 Docker 部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .
RUN pip install -e .

# 配置环境变量
ENV OPENAI_API_KEY=sk-your-key-here

ENTRYPOINT ["codelens"]
CMD ["review", "/app/src"]
```

```bash
# 构建镜像
docker build -t codelens .

# 运行审查
docker run --rm -v $(pwd)/src:/app/src codelens review /app/src
```

### 🔄 CI/CD 集成示例

**GitHub Actions：**

```yaml
name: Code Review

on: [pull_request]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install CodeLens
        run: pip install git+https://github.com/gitstq/CodeLens.git

      - name: Run Code Review
        run: codelens review . --git-diff --output json --output-file report.json --severity warning
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}

      - name: Upload Report
        uses: actions/upload-artifact@v4
        with:
          name: codelens-report
          path: report.json
```

**GitLab CI：**

```yaml
code_review:
  stage: test
  image: python:3.11
  before_script:
    - pip install git+https://github.com/gitstq/CodeLens.git
  script:
    - codelens review . --git-diff --output json --output-file report.json --severity warning
  artifacts:
    paths:
      - report.json
  variables:
    OPENAI_API_KEY: $CI_OPENAI_API_KEY
```

---

## 🤝 贡献指南

我们欢迎并感谢每一位贡献者！以下是参与贡献的流程：

### 🔄 贡献流程

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feature/your-feature-name`
3. 提交变更：`git commit -m "feat: 添加某功能"`
4. 推送分支：`git push origin feature/your-feature-name`
5. 提交 **Pull Request**

### 📐 代码规范

- 遵循 PEP 8 编码规范
- 为新增函数编写文档字符串
- 为新功能编写对应的单元测试
- 提交信息遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范

### 🧪 运行测试

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 运行全部测试
pytest

# 运行测试并生成覆盖率报告
pytest --cov=codelens tests/
```

### 💬 反馈与建议

- 通过 [GitHub Issues](https://github.com/gitstq/CodeLens/issues) 提交 Bug 或功能建议
- 在 Discussions 中分享使用心得和最佳实践

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2025 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>

---

<a id="繁體中文"></a>

<p align="center">
  <h1 align="center">🔍 CodeLens</h1>
  <p align="center"><b>輕量級終端 AI 程式碼審查工具</b></p>
  <p align="center">
    <i>一行指令，讓 AI 成為你的程式碼審查助手</i>
  </p>
</p>

---

## 🎉 專案介紹

**CodeLens** 是一款輕量級的終端 AI 程式碼審查 CLI 工具，旨在協助開發者在命令列中快速獲得高品質的程式碼審查回饋。

它融合了**靜態分析**與**大型語言模型（LLM）智慧審查**兩種能力，從程式碼品質、安全漏洞、效能最佳化、程式碼風格四個維度對程式碼進行全面體檢，並支援 Git Diff 增量審查，讓你只關注真正需要審查的變更。

### 🤔 為什麼選擇 CodeLens？

| 比較項目 | 傳統 Linter | 線上 AI 審查 | **CodeLens** |
|----------|------------|-------------|-------------|
| 執行環境 | 本機 | 雲端 | **本機終端** |
| 審查維度 | 單一規則 | 通用建議 | **四維分析 + AI** |
| Git 整合 | 部分支援 | 不支援 | **原生支援** |
| 自訂規則 | 複雜 | 不支援 | **YAML 設定** |
| 依賴數量 | 多 | 無 | **僅 3 個** |
| 資料隱私 | 本機 | 上傳雲端 | **本機 / 自選模型** |

---

## ✨ 核心特性

- 🔍 **多 LLM 後端支援** — 靈活對接 OpenAI、Anthropic、Ollama，依需求選擇雲端或本機模型
- 🛡️ **四維度靜態分析** — 程式碼品質 / 安全漏洞 / 效能最佳化 / 程式碼風格，一次審查全面覆蓋
- 📊 **多格式報告輸出** — 終端彩色表格 / JSON / Markdown / HTML，適配不同場景
- 🔄 **Git Diff 增量審查** — 僅審查變更程式碼，精準高效，完美融入開發工作流程
- ⚡ **零複雜依賴** — 僅依賴 httpx、rich、pyyaml，安裝即用
- 🎯 **自訂 YAML 規則** — 透過設定檔定義團隊專屬審查規則
- 🌐 **40+ 程式語言** — 自動偵測檔案類型，覆蓋主流程式語言
- 🎨 **Rich 終端體驗** — 彩色輸出、表格展示、面板佈局，終端也能賞心悅目
- 🔧 **靈活設定系統** — YAML 設定檔 + 環境變數 + 命令列參數，三層覆蓋

---

## 🚀 快速開始

### 📋 環境需求

- **Python** >= 3.8
- **Git**（可選，用於 Git Diff 審查功能）
- **LLM API Key** 或 **Ollama 本機服務**（至少配置其一）

### 📦 安裝

```bash
# 方式一：從 PyPI 安裝（推薦）
pip install git+https://github.com/gitstq/CodeLens.git

# 方式二：複製倉庫後本機安裝
git clone https://github.com/gitstq/CodeLens.git
cd CodeLens
pip install -e .
```

### ⚙️ 快速設定

```bash
# 查看目前設定
codelens config --show

# 設定 LLM 提供者
codelens config --set provider openai

# 設定 API Key（也可透過環境變數 OPENAI_API_KEY 配置）
codelens config --set openai.api_key sk-your-key-here

# 儲存設定到檔案
codelens config --set provider openai --save
```

> 💡 **提示**：設定檔預設儲存在 `~/.codelens/config.yaml`，你也可以直接編輯該檔案。

### 🏃 快速使用

```bash
# 審查單個檔案
codelens review main.py

# 審查整個目錄
codelens review src/

# 僅審查 Git 變更（未提交的檔案）
codelens review . --git-diff

# 僅審查已暫存的變更
codelens review . --git-diff --staged

# 使用 Ollama 本機模型
codelens review src/ --provider ollama --model codellama

# 使用 Anthropic Claude
codelens review src/ --provider anthropic --model claude-sonnet-4-20250514

# 輸出 HTML 報告
codelens review src/ --output html --output-file report.html

# 輸出 JSON 報告（便於 CI/CD 整合）
codelens review src/ --output json --output-file result.json

# 指定最低嚴重等級
codelens review src/ --severity warning

# 使用自訂規則檔案
codelens review src/ --rules my_rules.yaml
```

---

## 📖 詳細使用指南

### 🔧 子指令詳解

#### `review` — 程式碼審查

核心指令，對指定路徑的程式碼進行審查。

```bash
codelens review <path> [選項]
```

| 參數 | 說明 | 預設值 |
|------|------|--------|
| `path` | 檔案或目錄路徑 | （必填） |
| `-p, --provider` | LLM 提供者：`openai` / `anthropic` / `ollama` | `openai` |
| `-m, --model` | 模型名稱 | `gpt-4o-mini` |
| `-o, --output` | 輸出格式：`terminal` / `json` / `markdown` / `html` | `terminal` |
| `--output-file` | 輸出到檔案路徑 | （終端輸出） |
| `--rules` | 自訂規則 YAML 檔案路徑 | （無） |
| `--diff, --git-diff` | 僅審查 Git 變更 | `false` |
| `--staged` | 僅審查已暫存的變更 | `false` |
| `-s, --severity` | 最低嚴重等級：`info` / `warning` / `error` / `critical` | `info` |
| `-l, --language` | 指定程式語言（預設自動偵測） | （自動偵測） |
| `--no-color` | 停用彩色輸出 | `false` |

#### `config` — 設定管理

查看與修改 CodeLens 設定。

```bash
# 顯示目前完整設定
codelens config --show

# 設定單個設定項
codelens config --set provider ollama
codelens config --set model deepseek-coder

# 設定並儲存
codelens config --set provider anthropic --save

# 設定巢狀設定項
codelens config --set openai.base_url https://your-proxy.com/v1
```

#### `version` — 版本資訊

```bash
codelens version
```

### 📝 設定檔說明

設定檔路徑：`~/.codelens/config.yaml`

```yaml
# LLM 提供者設定
provider: openai
model: gpt-4o-mini

# 輸出設定
output_format: terminal
severity: info
no_color: false

# OpenAI 設定
openai:
  api_key: sk-your-key-here
  base_url: https://api.openai.com/v1

# Anthropic 設定
anthropic:
  api_key: sk-ant-your-key-here
  base_url: https://api.anthropic.com

# Ollama 設定
ollama:
  base_url: http://localhost:11434

# 審查設定
chunk_size: 50
rules_file: null

# 排除設定
exclude_dirs:
  - .git
  - __pycache__
  - node_modules
  - .venv
  - venv
  - dist
  - build

exclude_extensions:
  - .pyc
  - .pyo
  - .exe
  - .dll
  - .so
  - .png
  - .jpg
  - .gif
  - .svg
```

### 🌍 環境變數

所有設定項均可透過環境變數覆蓋，優先順序：**環境變數 > 命令列參數 > 設定檔 > 預設值**

| 環境變數 | 對應設定項 |
|----------|-----------|
| `CODELENS_PROVIDER` | `provider` |
| `CODELENS_MODEL` | `model` |
| `CODELENS_SEVERITY` | `severity` |
| `OPENAI_API_KEY` | `openai.api_key` |
| `OPENAI_BASE_URL` | `openai.base_url` |
| `ANTHROPIC_API_KEY` | `anthropic.api_key` |
| `ANTHROPIC_BASE_URL` | `anthropic.base_url` |
| `OLLAMA_BASE_URL` | `ollama.base_url` |

### 🎯 自訂規則

透過 YAML 檔案定義團隊專屬審查規則：

```yaml
# my_rules.yaml
rules:
  - name: "禁止使用 print 除錯"
    category: "style"
    severity: "warning"
    pattern: "print\\("
    suggestion: "請使用 logging 模組替代 print 陳述式"

  - name: "禁止硬編碼密碼"
    category: "security"
    severity: "critical"
    pattern: "(password|passwd|pwd)\\s*=\\s*['\"]"
    suggestion: "請使用環境變數或設定管理工具儲存敏感資訊"

  - name: "函式複雜度限制"
    category: "quality"
    severity: "warning"
    description: "單個函式不應超過 50 行"
    suggestion: "考慮將複雜函式拆分為多個小函式"
```

使用方式：

```bash
codelens review src/ --rules my_rules.yaml
```

### 📂 典型使用場景

#### 場景一：日常開發程式碼自查

```bash
# 審查目前修改的檔案
codelens review . --git-diff

# 審查已暫存的檔案（適合 commit 前檢查）
codelens review . --git-diff --staged
```

#### 場景二：專案全面體檢

```bash
# 審查整個專案，生成 HTML 報告
codelens review ./src --output html --output-file audit_report.html

# 僅關注嚴重問題
codelens review ./src --severity error
```

#### 場景三：CI/CD 整合

```bash
# 在 CI 中使用 JSON 輸出，便於後續處理
codelens review ./src --output json --output-file report.json --severity warning

# 利用退出碼判斷：存在 error 或 critical 等級問題時返回 1
codelens review ./src --severity error || echo "審查未通過！"
```

#### 場景四：本機離線審查

```bash
# 啟動 Ollama 服務後，使用本機模型
ollama pull codellama
codelens review ./src --provider ollama --model codellama
```

#### 場景五：多語言專案審查

```bash
# 自動偵測語言，審查混合專案
codelens review ./project/

# 僅審查特定語言檔案
codelens review ./project/ --language python
```

### 🌐 支援的程式語言

CodeLens 自動根據檔案副檔名偵測程式語言，目前支援：

| 類別 | 語言 |
|------|------|
| **Web 前端** | JavaScript、TypeScript、HTML、CSS、SCSS、Less、Vue、Svelte |
| **後端** | Python、Java、Go、Rust、PHP、Ruby、C#、Kotlin、Scala |
| **系統級** | C、C++、Objective-C、Swift、Dart |
| **腳本** | Shell、PowerShell、Lua、Perl、Groovy |
| **函數式** | Elixir、Erlang、Haskell、OCaml、F# |
| **資料 / 設定** | SQL、YAML、TOML、JSON、XML、Protobuf、HCL |
| **其他** | R、Markdown |

---

## 💡 設計思路與迭代規劃

### 🏗️ 設計理念

CodeLens 的設計遵循以下核心原則：

1. **輕量至上** — 僅依賴 3 個函式庫（httpx / rich / pyyaml），避免沉重的依賴樹
2. **雙引擎驅動** — 靜態分析提供即時回饋，LLM 提供深層語義理解，兩者互補
3. **漸進式審查** — 從單檔案到整個專案，從全量到增量，依需求選擇審查粒度
4. **隱私優先** — 支援 Ollama 本機模型，程式碼無需離開你的機器
5. **設定即程式碼** — YAML 規則檔案可納入版本控制，團隊共享審查標準

### 🗺️ 架構概覽

```
codelens/
├── cli.py              # CLI 入口，命令列參數解析
├── config.py           # 設定管理（YAML + 環境變數）
├── reviewer.py         # 核心審查引擎
├── git_integration.py  # Git 整合（diff 解析、變更偵測）
├── utils.py            # 工具函式（語言偵測、檔案過濾等）
├── analyzers/          # 靜態分析器
│   ├── quality.py      # 程式碼品質分析
│   ├── security.py     # 安全漏洞偵測
│   ├── performance.py  # 效能最佳化建議
│   └── style.py        # 程式碼風格檢查
├── llm/                # LLM 客戶端
│   ├── base.py         # 抽象基類
│   ├── openai_client.py
│   ├── anthropic_client.py
│   └── ollama_client.py
└── reporters/          # 報告生成器
    ├── base.py
    ├── json_reporter.py
    ├── markdown_reporter.py
    └── html_reporter.py
```

### 📅 迭代規劃

- [x] v1.0.0 — 核心功能：四維靜態分析 + LLM 審查 + 多格式輸出 + Git 整合
- [ ] v1.1.0 — 增強 Git 整合：支援 PR/MR 審查、commit 級別審查
- [ ] v1.2.0 — IDE 外掛：VS Code / JetBrains 擴充功能
- [ ] v1.3.0 — 團隊協作：審查結果共享、歷史對比、趨勢分析
- [ ] v2.0.0 — 外掛系統：第三方分析器、自訂 LLM 後端接入

---

## 📦 打包與部署指南

### 🏗️ 從原始碼建構

```bash
# 複製倉庫
git clone https://github.com/gitstq/CodeLens.git
cd CodeLens

# 安裝建構依賴
pip install build

# 建構 wheel 和 sdist
python -m build

# 建構產物在 dist/ 目錄下
ls dist/
# codelens-1.0.0-py3-none-any.whl
# codelens-1.0.0.tar.gz
```

### 📤 發佈到 PyPI

```bash
# 安裝 twine
pip install twine

# 上傳到 PyPI（需要帳號和 API Token）
twine upload dist/*
```

### 🐳 Docker 部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .
RUN pip install -e .

# 設定環境變數
ENV OPENAI_API_KEY=sk-your-key-here

ENTRYPOINT ["codelens"]
CMD ["review", "/app/src"]
```

```bash
# 建構映像檔
docker build -t codelens .

# 執行審查
docker run --rm -v $(pwd)/src:/app/src codelens review /app/src
```

### 🔄 CI/CD 整合範例

**GitHub Actions：**

```yaml
name: Code Review

on: [pull_request]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install CodeLens
        run: pip install git+https://github.com/gitstq/CodeLens.git

      - name: Run Code Review
        run: codelens review . --git-diff --output json --output-file report.json --severity warning
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}

      - name: Upload Report
        uses: actions/upload-artifact@v4
        with:
          name: codelens-report
          path: report.json
```

**GitLab CI：**

```yaml
code_review:
  stage: test
  image: python:3.11
  before_script:
    - pip install git+https://github.com/gitstq/CodeLens.git
  script:
    - codelens review . --git-diff --output json --output-file report.json --severity warning
  artifacts:
    paths:
      - report.json
  variables:
    OPENAI_API_KEY: $CI_OPENAI_API_KEY
```

---

## 🤝 貢獻指南

我們歡迎並感謝每一位貢獻者！以下是參與貢獻的流程：

### 🔄 貢獻流程

1. **Fork** 本倉庫
2. 建立特性分支：`git checkout -b feature/your-feature-name`
3. 提交變更：`git commit -m "feat: 新增某功能"`
4. 推送分支：`git push origin feature/your-feature-name`
5. 提交 **Pull Request**

### 📐 程式碼規範

- 遵循 PEP 8 編碼規範
- 為新增函式撰寫文件字串
- 為新功能撰寫對應的單元測試
- 提交資訊遵循 [Conventional Commits](https://www.conventionalcommits.org/) 規範

### 🧪 執行測試

```bash
# 安裝開發依賴
pip install -e ".[dev]"

# 執行全部測試
pytest

# 執行測試並生成覆蓋率報告
pytest --cov=codelens tests/
```

### 💬 回饋與建議

- 透過 [GitHub Issues](https://github.com/gitstq/CodeLens/issues) 提交 Bug 或功能建議
- 在 Discussions 中分享使用心得與最佳實踐

---

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

```
MIT License

Copyright (c) 2025 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>

---

<a id="english"></a>

<p align="center">
  <h1 align="center">🔍 CodeLens</h1>
  <p align="center"><b>Lightweight Terminal AI Code Review Tool</b></p>
  <p align="center">
    <i>One command to make AI your code review assistant</i>
  </p>
</p>

---

## 🎉 About CodeLens

**CodeLens** is a lightweight terminal AI code review CLI tool designed to help developers get high-quality code review feedback right from the command line.

It combines **static analysis** with **Large Language Model (LLM) intelligent review** to perform comprehensive code audits across four dimensions: code quality, security vulnerabilities, performance optimization, and code style. It also supports Git Diff incremental review, so you only review what actually changed.

### 🤔 Why CodeLens?

| Feature | Traditional Linter | Online AI Review | **CodeLens** |
|---------|-------------------|-----------------|-------------|
| Environment | Local | Cloud | **Local Terminal** |
| Review Dimensions | Single ruleset | Generic advice | **4-Dimension + AI** |
| Git Integration | Partial | None | **Native Support** |
| Custom Rules | Complex | None | **YAML Config** |
| Dependencies | Many | None | **Only 3** |
| Data Privacy | Local | Upload to cloud | **Local / Model of Choice** |

---

## ✨ Key Features

- 🔍 **Multi-LLM Backend Support** — Flexible integration with OpenAI, Anthropic, and Ollama; choose between cloud or local models
- 🛡️ **Four-Dimension Static Analysis** — Code quality / Security vulnerabilities / Performance optimization / Code style — all covered in one pass
- 📊 **Multi-Format Report Output** — Colorful terminal tables / JSON / Markdown / HTML to fit different workflows
- 🔄 **Git Diff Incremental Review** — Review only changed code, precisely and efficiently, fitting seamlessly into your dev workflow
- ⚡ **Zero Complex Dependencies** — Only depends on httpx, rich, and pyyaml; install and go
- 🎯 **Custom YAML Rules** — Define team-specific review rules through configuration files
- 🌐 **40+ Programming Languages** — Auto-detect file types, covering all mainstream languages
- 🎨 **Rich Terminal Experience** — Colorized output, table display, panel layouts — a beautiful terminal experience
- 🔧 **Flexible Configuration** — YAML config files + environment variables + CLI arguments, three layers of override

---

## 🚀 Quick Start

### 📋 Prerequisites

- **Python** >= 3.8
- **Git** (optional, for Git Diff review features)
- **LLM API Key** or **Ollama local service** (at least one required)

### 📦 Installation

```bash
# Option 1: Install from PyPI (recommended)
pip install git+https://github.com/gitstq/CodeLens.git

# Option 2: Clone and install locally
git clone https://github.com/gitstq/CodeLens.git
cd CodeLens
pip install -e .
```

### ⚙️ Quick Configuration

```bash
# View current configuration
codelens config --show

# Set LLM provider
codelens config --set provider openai

# Set API Key (can also be configured via OPENAI_API_KEY env var)
codelens config --set openai.api_key sk-your-key-here

# Save configuration to file
codelens config --set provider openai --save
```

> 💡 **Tip**: The config file is saved to `~/.codelens/config.yaml` by default. You can also edit it directly.

### 🏃 Quick Usage

```bash
# Review a single file
codelens review main.py

# Review an entire directory
codelens review src/

# Review only Git changes (uncommitted files)
codelens review . --git-diff

# Review only staged changes
codelens review . --git-diff --staged

# Use Ollama local model
codelens review src/ --provider ollama --model codellama

# Use Anthropic Claude
codelens review src/ --provider anthropic --model claude-sonnet-4-20250514

# Output HTML report
codelens review src/ --output html --output-file report.html

# Output JSON report (for CI/CD integration)
codelens review src/ --output json --output-file result.json

# Set minimum severity level
codelens review src/ --severity warning

# Use custom rules file
codelens review src/ --rules my_rules.yaml
```

---

## 📖 Detailed Usage Guide

### 🔧 Command Reference

#### `review` — Code Review

The core command for reviewing code at a given path.

```bash
codelens review <path> [options]
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `path` | File or directory path | (required) |
| `-p, --provider` | LLM provider: `openai` / `anthropic` / `ollama` | `openai` |
| `-m, --model` | Model name | `gpt-4o-mini` |
| `-o, --output` | Output format: `terminal` / `json` / `markdown` / `html` | `terminal` |
| `--output-file` | Output to file path | (terminal output) |
| `--rules` | Custom rules YAML file path | (none) |
| `--diff, --git-diff` | Review only Git changes | `false` |
| `--staged` | Review only staged changes | `false` |
| `-s, --severity` | Minimum severity: `info` / `warning` / `error` / `critical` | `info` |
| `-l, --language` | Specify programming language (auto-detect by default) | (auto-detect) |
| `--no-color` | Disable colored output | `false` |

#### `config` — Configuration Management

View and modify CodeLens configuration.

```bash
# Show full current configuration
codelens config --show

# Set a single config item
codelens config --set provider ollama
codelens config --set model deepseek-coder

# Set and save
codelens config --set provider anthropic --save

# Set nested config item
codelens config --set openai.base_url https://your-proxy.com/v1
```

#### `version` — Version Info

```bash
codelens version
```

### 📝 Configuration File

Config file path: `~/.codelens/config.yaml`

```yaml
# LLM provider configuration
provider: openai
model: gpt-4o-mini

# Output configuration
output_format: terminal
severity: info
no_color: false

# OpenAI configuration
openai:
  api_key: sk-your-key-here
  base_url: https://api.openai.com/v1

# Anthropic configuration
anthropic:
  api_key: sk-ant-your-key-here
  base_url: https://api.anthropic.com

# Ollama configuration
ollama:
  base_url: http://localhost:11434

# Review configuration
chunk_size: 50
rules_file: null

# Exclusion configuration
exclude_dirs:
  - .git
  - __pycache__
  - node_modules
  - .venv
  - venv
  - dist
  - build

exclude_extensions:
  - .pyc
  - .pyo
  - .exe
  - .dll
  - .so
  - .png
  - .jpg
  - .gif
  - .svg
```

### 🌍 Environment Variables

All configuration items can be overridden via environment variables. Priority: **Environment Variables > CLI Arguments > Config File > Defaults**

| Environment Variable | Config Key |
|---------------------|------------|
| `CODELENS_PROVIDER` | `provider` |
| `CODELENS_MODEL` | `model` |
| `CODELENS_SEVERITY` | `severity` |
| `OPENAI_API_KEY` | `openai.api_key` |
| `OPENAI_BASE_URL` | `openai.base_url` |
| `ANTHROPIC_API_KEY` | `anthropic.api_key` |
| `ANTHROPIC_BASE_URL` | `anthropic.base_url` |
| `OLLAMA_BASE_URL` | `ollama.base_url` |

### 🎯 Custom Rules

Define team-specific review rules through a YAML file:

```yaml
# my_rules.yaml
rules:
  - name: "No print debugging"
    category: "style"
    severity: "warning"
    pattern: "print\\("
    suggestion: "Use the logging module instead of print statements"

  - name: "No hardcoded passwords"
    category: "security"
    severity: "critical"
    pattern: "(password|passwd|pwd)\\s*=\\s*['\"]"
    suggestion: "Use environment variables or a secrets manager for sensitive data"

  - name: "Function complexity limit"
    category: "quality"
    severity: "warning"
    description: "A single function should not exceed 50 lines"
    suggestion: "Consider breaking complex functions into smaller ones"
```

Usage:

```bash
codelens review src/ --rules my_rules.yaml
```

### 📂 Common Use Cases

#### Use Case 1: Daily Development Self-Review

```bash
# Review currently modified files
codelens review . --git-diff

# Review staged files (great for pre-commit checks)
codelens review . --git-diff --staged
```

#### Use Case 2: Full Project Audit

```bash
# Review the entire project and generate an HTML report
codelens review ./src --output html --output-file audit_report.html

# Focus on severe issues only
codelens review ./src --severity error
```

#### Use Case 3: CI/CD Integration

```bash
# Use JSON output in CI for downstream processing
codelens review ./src --output json --output-file report.json --severity warning

# Use exit code to gate: returns 1 when error or critical issues are found
codelens review ./src --severity error || echo "Review failed!"
```

#### Use Case 4: Local Offline Review

```bash
# After starting Ollama, use a local model
ollama pull codellama
codelens review ./src --provider ollama --model codellama
```

#### Use Case 5: Multi-Language Project Review

```bash
# Auto-detect languages and review a mixed project
codelens review ./project/

# Review only specific language files
codelens review ./project/ --language python
```

### 🌐 Supported Languages

CodeLens automatically detects programming languages based on file extensions. Currently supported:

| Category | Languages |
|----------|-----------|
| **Web Frontend** | JavaScript, TypeScript, HTML, CSS, SCSS, Less, Vue, Svelte |
| **Backend** | Python, Java, Go, Rust, PHP, Ruby, C#, Kotlin, Scala |
| **Systems** | C, C++, Objective-C, Swift, Dart |
| **Scripting** | Shell, PowerShell, Lua, Perl, Groovy |
| **Functional** | Elixir, Erlang, Haskell, OCaml, F# |
| **Data / Config** | SQL, YAML, TOML, JSON, XML, Protobuf, HCL |
| **Other** | R, Markdown |

---

## 💡 Design Philosophy & Roadmap

### 🏗️ Design Principles

CodeLens is built on these core principles:

1. **Lightweight First** — Only 3 dependencies (httpx / rich / pyyaml), avoiding heavy dependency trees
2. **Dual-Engine Driven** — Static analysis for instant feedback, LLM for deep semantic understanding — complementary strengths
3. **Progressive Review** — From single files to entire projects, from full scans to incremental diffs — choose your granularity
4. **Privacy First** — Ollama local model support means your code never leaves your machine
5. **Configuration as Code** — YAML rule files can be version-controlled, sharing review standards across teams

### 🗺️ Architecture Overview

```
codelens/
├── cli.py              # CLI entry point, argument parsing
├── config.py           # Configuration management (YAML + env vars)
├── reviewer.py         # Core review engine
├── git_integration.py  # Git integration (diff parsing, change detection)
├── utils.py            # Utilities (language detection, file filtering, etc.)
├── analyzers/          # Static analyzers
│   ├── quality.py      # Code quality analysis
│   ├── security.py     # Security vulnerability detection
│   ├── performance.py  # Performance optimization suggestions
│   └── style.py        # Code style checks
├── llm/                # LLM clients
│   ├── base.py         # Abstract base class
│   ├── openai_client.py
│   ├── anthropic_client.py
│   └── ollama_client.py
└── reporters/          # Report generators
    ├── base.py
    ├── json_reporter.py
    ├── markdown_reporter.py
    └── html_reporter.py
```

### 📅 Roadmap

- [x] v1.0.0 — Core features: 4-dimension static analysis + LLM review + multi-format output + Git integration
- [ ] v1.1.0 — Enhanced Git integration: PR/MR review, commit-level review
- [ ] v1.2.0 — IDE plugins: VS Code / JetBrains extensions
- [ ] v1.3.0 — Team collaboration: review result sharing, history comparison, trend analysis
- [ ] v2.0.0 — Plugin system: third-party analyzers, custom LLM backend integration

---

## 📦 Packaging & Deployment Guide

### 🏗️ Building from Source

```bash
# Clone the repository
git clone https://github.com/gitstq/CodeLens.git
cd CodeLens

# Install build dependencies
pip install build

# Build wheel and sdist
python -m build

# Build artifacts are in the dist/ directory
ls dist/
# codelens-1.0.0-py3-none-any.whl
# codelens-1.0.0.tar.gz
```

### 📤 Publishing to PyPI

```bash
# Install twine
pip install twine

# Upload to PyPI (requires account and API token)
twine upload dist/*
```

### 🐳 Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .
RUN pip install -e .

# Set environment variables
ENV OPENAI_API_KEY=sk-your-key-here

ENTRYPOINT ["codelens"]
CMD ["review", "/app/src"]
```

```bash
# Build the image
docker build -t codelens .

# Run a review
docker run --rm -v $(pwd)/src:/app/src codelens review /app/src
```

### 🔄 CI/CD Integration Examples

**GitHub Actions:**

```yaml
name: Code Review

on: [pull_request]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install CodeLens
        run: pip install git+https://github.com/gitstq/CodeLens.git

      - name: Run Code Review
        run: codelens review . --git-diff --output json --output-file report.json --severity warning
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}

      - name: Upload Report
        uses: actions/upload-artifact@v4
        with:
          name: codelens-report
          path: report.json
```

**GitLab CI:**

```yaml
code_review:
  stage: test
  image: python:3.11
  before_script:
    - pip install git+https://github.com/gitstq/CodeLens.git
  script:
    - codelens review . --git-diff --output json --output-file report.json --severity warning
  artifacts:
    paths:
      - report.json
  variables:
    OPENAI_API_KEY: $CI_OPENAI_API_KEY
```

---

## 🤝 Contributing

We welcome and appreciate every contributor! Here's how to get involved:

### 🔄 Contribution Workflow

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Commit your changes: `git commit -m "feat: add some feature"`
4. Push the branch: `git push origin feature/your-feature-name`
5. Submit a **Pull Request**

### 📐 Code Standards

- Follow PEP 8 coding conventions
- Write docstrings for new functions
- Write unit tests for new features
- Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification for commit messages

### 🧪 Running Tests

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run all tests
pytest

# Run tests with coverage report
pytest --cov=codelens tests/
```

### 💬 Feedback & Suggestions

- Submit bugs or feature requests via [GitHub Issues](https://github.com/gitstq/CodeLens/issues)
- Share your experience and best practices in Discussions

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

```
MIT License

Copyright (c) 2025 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
