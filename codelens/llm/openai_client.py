"""
OpenAI兼容客户端模块

支持OpenAI、DeepSeek、Moonshot等兼容OpenAI API格式的LLM服务。
使用httpx发送HTTP请求，不依赖openai SDK。
"""

import os
from typing import List, Optional

import httpx

from .base import BaseLLMClient, ReviewIssue


class OpenAIClient(BaseLLMClient):
    """OpenAI兼容API客户端

    支持所有兼容OpenAI Chat Completions API格式的服务，
    包括OpenAI、DeepSeek、Moonshot等。

    环境变量:
        OPENAI_API_KEY: API密钥
        OPENAI_BASE_URL: API基础URL（可选，默认为OpenAI官方地址）
    """

    def __init__(self, model: str = "gpt-4o-mini", api_key: Optional[str] = None,
                 base_url: Optional[str] = None, timeout: int = 60) -> None:
        """初始化OpenAI客户端

        Args:
            model: 模型名称
            api_key: API密钥，为None时从环境变量读取
            base_url: API基础URL，为None时从环境变量读取
            timeout: 请求超时时间（秒）
        """
        super().__init__(model=model, timeout=timeout)
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL", "")
                         or "https://api.openai.com/v1")
        # 确保base_url不以斜杠结尾
        self.base_url = self.base_url.rstrip("/")

    def review_code(self, code: str, language: str,
                    rules: Optional[str] = None) -> List[ReviewIssue]:
        """使用OpenAI API审查代码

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
        """发送请求到OpenAI兼容API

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
                "未设置OpenAI API Key。请设置环境变量 OPENAI_API_KEY "
                "或通过参数传入 api_key。"
            )

        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.3,
            "max_tokens": 4096,
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()

            # 提取响应内容
            choices = data.get("choices", [])
            if choices:
                return choices[0].get("message", {}).get("content", "")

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
