"""数据源注册中心 - 插件化管理数据源，新增数据源只需在这里注册"""
import logging
from typing import List, Type

from sources.base import BaseSource
from sources.file_source import FileSource
from sources.api_source import APISource  # 新增：HTTP API 数据源

logger = logging.getLogger(__name__)

# 内置数据源注册表：键为数据源类型标识，值为对应的类
# 新增数据源时，只需在这里添加一行即可
BUILTIN_SOURCES: dict[str, Type[BaseSource]] = {
    "file": FileSource,
    "api": APISource,   # 已启用：HTTP API 数据源
    # 扩展示例（取消注释即可启用）：
    # "rss": RSSSource,
    # "db": DatabaseSource,
}


def create_sources(config: dict) -> List[BaseSource]:
    """
    根据配置字典批量创建数据源实例。

    配置格式示例：
        {
            "sources": [
                {"type": "file", "file_path": "data/news.json"},
                {"type": "file", "file_path": "data/stocks.csv"}
            ]
        }
    """
    sources = []
    for item in config.get("sources", []):
        source_type = item.get("type", "file")
        cls = BUILTIN_SOURCES.get(source_type)
        if not cls:
            logger.warning("Unknown source type: %s, skipping", source_type)
            continue
        try:
            # 动态创建实例，传入除 type 外的所有参数
            kwargs = {k: v for k, v in item.items() if k != "type"}
            instance = cls(**kwargs)
            sources.append(instance)
            logger.info("Created source: %s", instance.name)
        except Exception as exc:
            logger.error("Failed to create source %s: %s", source_type, exc)
    return sources


def register_source_type(name: str, cls: Type[BaseSource]) -> None:
    """
    动态注册新的数据源类型。
    在自定义扩展脚本中调用此函数即可添加新数据源。
    """
    BUILTIN_SOURCES[name] = cls
    logger.info("Registered new source type: %s", name)
