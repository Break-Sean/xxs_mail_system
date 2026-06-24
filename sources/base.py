"""数据源抽象基类 - 定义统一接口"""
from abc import ABC, abstractmethod
from typing import Any


class BaseSource(ABC):
    """所有数据源的抽象基类，子类必须实现 fetch() 方法"""

    @abstractmethod
    def fetch(self) -> Any:
        """
        获取数据并返回。
        返回类型可以是 dict / list / str，由具体数据源决定。
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """数据源名称标识"""
        pass
