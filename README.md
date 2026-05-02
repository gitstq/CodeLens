# CodeLens

轻量级终端AI代码审查工具。

## 安装

```bash
pip install -e .
```

## 使用

```bash
# 审查单个文件
codelens review main.py

# 审查整个目录
codelens review ./src

# 使用指定LLM提供商
codelens review ./src --provider openai --model gpt-4o-mini

# 审查Git变更
codelens review . --diff

# 输出为Markdown格式
codelens review ./src -o markdown --output-file report.md

# 查看配置
codelens config --show
```

## 配置

配置文件路径: `~/.codelens/config.yaml`

支持环境变量覆盖，详见文档。

## License

MIT
