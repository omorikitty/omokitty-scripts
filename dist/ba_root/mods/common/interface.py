from abc import ABC, abstractmethod
import threading
from models.stats import PlayerStats
from typing import List, Optional, Any


class Repository(ABC):
    def __init__(self) -> None:
        self._cache = {}
        self._lock = threading.Lock()

    @abstractmethod
    def get(self, id: str, default: Any = None):
        raise NotImplementedError

    @abstractmethod
    def add(self, **data: object):
        raise NotImplementedError

    def default(self, id: str, default: Any) -> Any:
        """create a default data"""

    @abstractmethod
    def batch(self, stats_data: list[PlayerStats]):
        raise NotImplementedError

    @abstractmethod
    def update(self, id: str, data: Any, final: Optional[bool] = False):
        raise NotImplementedError

    @abstractmethod
    def delete(self, id: str):
        raise NotImplementedError

    @abstractmethod
    def leave(self, id: str):
        raise NotImplementedError

    @abstractmethod
    def flush(self):
        raise NotImplementedError
