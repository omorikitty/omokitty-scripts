from abc import ABC, abstractmethod
from typing import Any


class DatabaseConnection(ABC):
    def __init__(self, config: dict) -> None:
        self._config = config

    @abstractmethod
    def connect(self, **kwargs) -> Any:
        """connect to database"""
        raise NotImplementedError

    @abstractmethod
    def close(self):
        """close database connection"""
        raise NotImplementedError

    def __getitem__(self, key) -> Any:
        pass
