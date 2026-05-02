"""
Ollama本地客户端模块

使用httpx与本地Ollama服务交互的客户端实现。
"""

from typing import List, Optional

import httpx

from .base import BaseLLMClient, ReviewIssue


class OllamaClient(BaseLLMClient):
    """Ollama本地LLM客户端

    连接本地运行的Ollama服务进行代码审查。
    默认连接地址: http://localhost:11434

    Attributes:
        base_url: Ollama服务地址
    """

    def __init__(self, model: str = "llama3", base_url: Optional[str] = None,
                 timeout: int = 120) -> None:
        """初始化Ollama客户端

        Args:
            model: 模型名称（需在Ollama中已安装）
            base_url: Ollama服务地址，默认为 http://localhost:11434
            timeout: 请求超时时间（秒），本地模型可能需要更长时间
        """
        super().__init__(model=model, timeout=timeout)
        self.base_url = (base_url or "http://localhost:11434").rstrip("/")

    def review_code(self, code: str, language: str,
                    rules: Optional[str] = None) -> List[ReviewIssue]:
        """使用Ollama本地模型审查代码

        Args:
            code: 要审查的代码
            language: 编程语言
            rules: 自定义审查规则

        Returns:
            审查结果列表
        """
        system_prompt, user_prompt = self._build_prompt(code, language, rules)
        response_text = self._send_request(system_prompt, user_prompt)
        return self.parse_response(response_text)

    def _send_request(self, system_prompt: str, user_prompt: str) -> str:
        """发送请求到Ollama API

        Args:
            system_prompt: 系统提示词
            user_prompt: 用户提示词

        Returns:
            LLM的响应文本

        Raises:
            RuntimeError: 请求失败时抛出
        """
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
            "options": {
                "temperature": 0.3,
                "num_predict": 4096,
            },
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()

            # 提取响应内容
            message = data.get("message", {})
            return message.get("content", "")

        except httpx.ConnectError:
            raise RuntimeError(
                f"无法连接到Ollama服务 ({self.base_url})。"
                "请确保Ollama正在运行。安装指南: https://ollama.ai"
            )
        except httpx.TimeoutException:
            raise RuntimeError(
                f"请求超时（{self.timeout}秒）。本地模型推理可能较慢，"
                "请尝试增加超时时间或使用更小的模型。"
            )
        except httpx.HTTPStatusError as e:
            error_detail = ""
            try:
                error_data = e.response.json()
                error_detail = error_data.get("error", str(e))
            except Exception:
                error_detail = str(e)
            raise RuntimeError(f"Ollama请求失败 (HTTP {e.response.status_code}): {error_detail}")
        except httpx.RequestError as e:
            raise RuntimeError(f"Ollama请求失败: {e}")

    def check_connection(self) -> bool:
        """检查Ollama服务是否可用

        Returns:
            True表示服务可用
        """
        try:
            with httpx.Client(timeout=5) as client:
                response = client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except Exception:
            return False

    def list_models(self) -> List[str]:
        """获取本地已安装的模型列表

        Returns:
            模型名称列表
        """
        try:
            with httpx.Client(timeout=10) as client:
                response = client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
                data = response.json()

            models = data.get("models", [])
            return [m.get("name", "") for m in models if m.get("name")]
        except Exception:
            return []
