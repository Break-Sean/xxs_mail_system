"""文件数据源 - 从 JSON / CSV 文件读取结构化数据"""
import json
import logging
from pathlib import Path
from typing import Any

from sources.base import BaseSource

logger = logging.getLogger(__name__)


class FileSource(BaseSource):
    """读取本地 JSON 或 CSV 文件作为数据源"""

    def __init__(self, file_path: str) -> None:
        self.file_path = Path(file_path)

    @property
    def name(self) -> str:
        return f"FileSource({self.file_path.name})"

    def fetch(self) -> Any:
        """读取文件并返回结构化数据"""
        if not self.file_path.exists():
            logger.error("Data file not found: %s", self.file_path)
            return None

        suffix = self.file_path.suffix.lower()
        try:
            with self.file_path.open("r", encoding="utf-8") as f:
                if suffix == ".json":
                    return json.load(f)
                elif suffix == ".csv":
                    # 简单 CSV 读取（首行标题），生产环境可用 pandas
                    lines = [line.strip() for line in f if line.strip()]
                    if not lines:
                        return []
                    headers = lines[0].split(",")
                    rows = []
                    for line in lines[1:]:
                        values = line.split(",")
                        rows.append(dict(zip(headers, values)))
                    return rows
                else:
                    # 纯文本
                    return f.read()
        except Exception as exc:
            logger.error("Failed to read file %s: %s", self.file_path, exc)
            return None
