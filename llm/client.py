"""大模型客户端 - 兼容 OpenAI 风格 API 的通用封装"""
import logging
from typing import Optional

import requests

from config.settings import settings

logger = logging.getLogger(__name__)


class LLMClient:
    """
    通用大模型 HTTP 客户端。
    支持所有 OpenAI 兼容接口（OpenAI、Kimi、DeepSeek、Azure 等）。
    """

    def __init__(self) -> None:
        self.api_key = settings.LLM_API_KEY
        self.base_url = settings.LLM_BASE_URL.rstrip("/")
        self.model = settings.LLM_MODEL
        self.max_tokens = settings.LLM_MAX_TOKENS
        self.temperature = settings.LLM_TEMPERATURE
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def chat(self, system_prompt: str, user_prompt: str) -> Optional[str]:
        """
        发起 ChatCompletion 请求。

        :param system_prompt: 系统角色提示词
        :param user_prompt: 用户输入内容
        :return: 模型生成的文本，失败时返回 None
        """
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
        }

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=120,
            )
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            logger.info("LLM request succeeded | model=%s | tokens_used=%s",
                        self.model, data.get("usage", {}))
            return content.strip()
        except requests.exceptions.RequestException as exc:
            logger.error("LLM request failed: %s", exc)
            return None
        except (KeyError, IndexError) as exc:
            logger.error("LLM response parsing failed: %s", exc)
            return None
