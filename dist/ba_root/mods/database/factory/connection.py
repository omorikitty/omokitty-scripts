import asyncio
import logging
import weakref

from models.database.base_connection import DatabaseConnection
from models.database.enums import DatabaseType
from common.config.config_loader import ConfigFactory
from typing import Dict, Type
from efro.terminal import Clr
import babase


class ConnectionFactory:
    _connections: Dict[DatabaseType, Type[DatabaseConnection]] = {}
    _active: Dict[DatabaseType, DatabaseConnection] = {}

    @classmethod
    def register(cls, name: DatabaseType):
        def deco(conn_cls: Type[DatabaseConnection]):
            if not issubclass(conn_cls, DatabaseConnection):
                raise TypeError(f"{conn_cls.__name__} must inherit from DatabaseConnection")
            cls._connections[name] = conn_cls
            return conn_cls

        return deco

    @classmethod
    def create(cls, typedb: DatabaseType) -> DatabaseConnection:
        if typedb in cls._active:
            return cls._active[typedb]

        if typedb not in cls._connections:
            raise ValueError(f"Unsupported database type: {typedb}")

        config = ConfigFactory.get('config.toml', typedb)
        instance = cls._connections[typedb](config)
        instance.connect()
        cls._active[typedb] = instance

        return instance

    @classmethod
    def close_all(cls) -> None:
        logging.warning('closing %d connections...', len(cls._active))
        for typedb, conn in list(cls._active.items()):
            try:
                conn.close()
            except Exception:
                logging.warning('error closing %s', typedb)
        cls._active.clear()
