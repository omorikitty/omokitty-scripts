import asyncio
import logging
from typing import Dict, Tuple, Type

from common.interface import Repository
from database.factory.connection import ConnectionFactory
from models.database.enums import DatabaseType


class RepositoryFactory:
    _repositories: Dict[DatabaseType, Type[DatabaseType]] = {}
    _instances: Dict[Tuple[DatabaseType, tuple], Repository] = {}

    @classmethod
    def register(cls, name: DatabaseType):
        def deco(repoclass):
            cls._repositories[name] = repoclass
            # print(f'[DATABASE REPOSITORY] Registered: {name} -> {repoclass.__name__}')
            return repoclass

        return deco

    @classmethod
    def create(cls, database_type, *args) -> Repository:
        if database_type not in cls._repositories:
            raise ValueError(f'{database_type} Repository Not Supported')

        key = (database_type, args)

        if key in cls._instances:
            return cls._instances[key]

        repository = cls._repositories[database_type]
        client = ConnectionFactory.create(database_type)
        instance = repository(client, *args)
        cls._instances[key] = instance
        return instance

    @classmethod
    def flush_all(cls) -> None:
        for repo in list(cls._instances.values()):
            try:
                repo.flush()
            except Exception:
                logging.warning('error al volcar %r', repo)

    @classmethod
    def getrepository(cls, db: DatabaseType, *args) -> Repository:
        """Acceso instantáneo (sin await) a un repositorio ya precargado."""
        cache_key = (db, args)
        if cache_key not in cls._instances:
            raise RuntimeError(
                f"Repository {(db, args)} no ha sido precargado. Llama a preload() al iniciar."
            )
        return cls._instances[cache_key]
