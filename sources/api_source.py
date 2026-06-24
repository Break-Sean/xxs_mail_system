"""HTTP API 数据源示例 - 从远程接口拉取数据

用法（在 data/config.json 中配置）：
{
    "sources": [
        {
            "type": "api",
            "url": "https://api.example.com/data",
            "headers": {"Authorization": "Bearer xxx"},
            "timeout": 30
        }
    ]
}

注意：使用此数据源前，先在 sources/registry.py 的 BUILTIN_SOURCES 中取消注释 "api": APISource
"""
import logging
from typing import Any, Optional

import requests

from sources.base import BaseSource

logger = logging.getLogger(__name__)


class APISource(BaseSource):
    """通过 HTTP GET 请求获取远程 JSON 数据"""

    def __init__(
        self,
        url: str,
        headers: Optional[dict] = None,
        timeout: int = 30,
        name: Optional[str] = None,
    ) -> None:
        self.url = url
        self.headers = headers or {}
        self.timeout = timeout
        self._custom_name = name

    @property
    def name(self) -> str:
        return self._custom_name or f"APISource({self.url})"

    def fetch(self) -> Any:
        """发送 HTTP GET 请求并返回 JSON 数据"""
        try:
            response = requests.get(
                self.url,
                headers=self.headers,
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            logger.info("API fetch succeeded | url=%s | size=%d bytes", self.url, len(str(data)))
            return data
        except requests.exceptions.RequestException as exc:
            logger.error("API fetch failed: %s", exc)
            return None
        except Exception as exc:
            logger.error("API response parsing failed: %s", exc)
            return None
