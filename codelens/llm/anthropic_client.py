"""
Anthropic客户端模块

使用httpx与Anthropic Claude API交互的客户端实现。
"""

import os
from typing import List, Optional

import httpx

from .base import BaseLLMClient, ReviewIssue


class AnthropicClient(BaseLLMClient):
    """Anthropic Claude API客户端

    环境变量:
        ANTHROPIC_API_KEY: Anthropic API密钥
        ANTHROPIC_BASE_URL: API基础URL（可选）
    """

    def __init__(self, model: str = "claude-3-haiku-20240307",
                 api_key: Optional[str] = None,
                 base_url: Optional[str] = None,
                 timeout: int = 60) -> None:
        """初始化Anthropic客户端

        Args:
            model: 模型名称
            api_key: API密钥，为None时从环境变量读取
            base_url: API基础URL，为None时从环境变量读取
            timeout: 请求超时时间（秒）
        """
        super().__init__(model=model, timeout=timeout)
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        self.base_url = (base_url or os.environ.get("ANTHROPIC_BASE_URL", "")
                         or "https://api.anthropic.com")
        self.base_url = self.base_url.rstrip("/")
        self.api_version = "2023-06-01"

    def review_code(self, code: str, language: str,
                    rules: Optional[str] = None) -> List[ReviewIssue]:
        """使用Anthropic API审查代码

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
        """发送请求到Anthropic API

        Args:
            system_prompt: 系统提示词
            user_prompt: 用户提示词

        Returns:
            LLM的响应文本

        Raises:
            RuntimeError: API请求失败时抛出
        """
        if not self.api_key:
            raise RuntimeError(
                "未设置Anthropic API Key。请设置环境变量 ANTHROPIC_API_KEY "
                "或通过参数传入 api_key。"
            )

        url = f"{self.base_url}/v1/messages"
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": self.api_version,
            "content-type": "application/json",
        }
        payload = {
            "model": self.model,
            "max_tokens": 4096,
            "system": system_prompt,
            "messages": [
                {"role": "user", "content": user_prompt},
            ],
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()

            # 提取响应内容
            content_blocks = data.get("content", [])
            for block in content_blocks:
                if block.get("type") == "text":
                    return block.get("text", "")

            raise RuntimeError("API返回了空的响应内容")

        except httpx.TimeoutException:
            raise RuntimeError(f"请求超时（{self.timeout}秒），请检查网络连接或增加超时时间")
        except httpx.HTTPStatusError as e:
            error_detail = ""
            try:
                error_data = e.response.json()
                error_detail = error_data.get("error", {}).get("message", str(e))
            except Exception:
                error_detail = str(e)
            raise RuntimeError(f"API请求失败 (HTTP {e.response.status_code}): {error_detail}")
        except httpx.RequestError as e:
            raise RuntimeError(f"网络请求失败: {e}")
