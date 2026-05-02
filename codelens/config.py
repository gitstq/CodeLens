"""
配置管理模块

负责加载和管理CodeLens的配置，支持YAML配置文件和环境变量覆盖。
默认配置路径: ~/.codelens/config.yaml
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional

try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False


# 默认配置
DEFAULT_CONFIG: Dict[str, Any] = {
    "provider": "openai",
    "model": "gpt-4o-mini",
    "output_format": "terminal",
    "severity": "info",
    "language": None,
    "no_color": False,
    "openai": {
        "api_key": "",
        "base_url": "https://api.openai.com/v1",
    },
    "anthropic": {
        "api_key": "",
        "base_url": "https://api.anthropic.com",
    },
    "ollama": {
        "base_url": "http://localhost:11434",
    },
    "rules_file": None,
    "chunk_size": 50,
    "exclude_dirs": [".git", "__pycache__", "node_modules", ".venv", "venv", "dist", "build"],
    "exclude_extensions": [".pyc", ".pyo", ".exe", ".dll", ".so", ".dylib", ".bin", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico"],
}


class Config:
    """配置管理类，支持从YAML文件和环境变量加载配置"""

    def __init__(self, config_path: Optional[str] = None) -> None:
        """初始化配置管理器

        Args:
            config_path: 自定义配置文件路径，为None时使用默认路径
        """
        self._config: Dict[str, Any] = DEFAULT_CONFIG.copy()
        self._config_path = config_path or os.path.expanduser("~/.codelens/config.yaml")
        self._load_config()

    def _load_config(self) -> None:
        """从YAML文件加载配置"""
        if not YAML_AVAILABLE:
            return

        config_file = Path(self._config_path)
        if not config_file.exists():
            return

        try:
            with open(config_file, "r", encoding="utf-8") as f:
                file_config = yaml.safe_load(f)
                if file_config and isinstance(file_config, dict):
                    self._deep_merge(self._config, file_config)
        except (yaml.YAMLError, IOError) as e:
            # 配置文件加载失败时使用默认配置，不中断程序
            print(f"[警告] 配置文件加载失败: {e}")

        # 环境变量覆盖
        self._load_env_overrides()

    def _deep_merge(self, base: Dict[str, Any], override: Dict[str, Any]) -> None:
        """深度合并字典

        Args:
            base: 基础字典（会被修改）
            override: 覆盖字典
        """
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value

    def _load_env_overrides(self) -> None:
        """从环境变量加载配置覆盖"""
        env_mapping = {
            "CODELENS_PROVIDER": ("provider", str),
            "CODELENS_MODEL": ("model", str),
            "CODELENS_OUTPUT_FORMAT": ("output_format", str),
            "CODELENS_SEVERITY": ("severity", str),
            "CODELENS_LANGUAGE": ("language", str),
            "OPENAI_API_KEY": ("openai.api_key", str),
            "OPENAI_BASE_URL": ("openai.base_url", str),
            "ANTHROPIC_API_KEY": ("anthropic.api_key", str),
            "ANTHROPIC_BASE_URL": ("anthropic.base_url", str),
            "OLLAMA_BASE_URL": ("ollama.base_url", str),
        }

        for env_var, (config_key, _) in env_mapping.items():
            value = os.environ.get(env_var)
            if value is not None:
                self._set_nested(config_key, value)

    def _set_nested(self, key_path: str, value: Any) -> None:
        """设置嵌套配置值

        Args:
            key_path: 用点号分隔的配置路径，如 'openai.api_key'
            value: 要设置的值
        """
        keys = key_path.split(".")
        current = self._config
        for key in keys[:-1]:
            if key not in current or not isinstance(current[key], dict):
                current[key] = {}
            current = current[key]
        current[keys[-1]] = value

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值

        Args:
            key: 配置键名，支持点号分隔的嵌套路径
            default: 默认值

        Returns:
            配置值
        """
        keys = key.split(".")
        current = self._config
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return default
        return current

    def set(self, key: str, value: Any) -> None:
        """设置配置值

        Args:
            key: 配置键名，支持点号分隔的嵌套路径
            value: 要设置的值
        """
        self._set_nested(key, value)

    def to_dict(self) -> Dict[str, Any]:
        """返回配置字典的副本

        Returns:
            配置字典
        """
        return self._config.copy()

    def save(self, config_path: Optional[str] = None) -> None:
        """保存配置到YAML文件

        Args:
            config_path: 自定义保存路径，为None时使用默认路径
        """
        if not YAML_AVAILABLE:
            print("[错误] 需要安装PyYAML才能保存配置: pip install pyyaml")
            return

        save_path = config_path or self._config_path
        save_file = Path(save_path)
        save_file.parent.mkdir(parents=True, exist_ok=True)

        try:
            with open(save_file, "w", encoding="utf-8") as f:
                yaml.dump(self._config, f, default_flow_style=False, allow_unicode=True)
            print(f"配置已保存到: {save_path}")
        except IOError as e:
            print(f"[错误] 配置保存失败: {e}")

    @property
    def config_path(self) -> str:
        """返回当前配置文件路径"""
        return self._config_path
