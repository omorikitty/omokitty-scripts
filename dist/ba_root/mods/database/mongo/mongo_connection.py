import asyncio
from dataclasses import dataclass
import threading
from typing import Any
from models.database.base_connection import DatabaseConnection
from database.factory.connection import ConnectionFactory
from pymongo.errors import ConnectionFailure

from pymongo import MongoClient
from pymongo.server_api import ServerApi
from models.database.enums import DatabaseType
import sys
import logging
import babase


@ConnectionFactory.register(DatabaseType.MONGODB)
class MongoConnection(DatabaseConnection):
    def __init__(self, config: dict) -> None:
        super().__init__(config)
        self._client: MongoClient | None = None
        self.uri = self._config.get('uri')
        self.db = self._config.get('database', 'bs')

    def connect(self, **kwargs) -> MongoClient:
        if self._client is None:
            self._client = MongoClient(
                self.uri,
                connectTimeoutMS=2000,
                **kwargs,
            )
            try:

                self._client.admin.command('ping')
                logging.warning(f"[MONGODB] Connection Succesfully!")
                # self._client.admin.command("ping")
            except ConnectionFailure as e:
                self._client = None
                logging.warning(f"[MONGODB] Connection Error: {e}")
                babase.quit()
                raise

        return self._client

    def close(self):
        """Cerrar conexión"""
        if self._client:
            self._client.close()
            self._client = None
            logging.warning("[MONGODB] Connection closed")

    def __getitem__(self, key: str):
        if self._client is None:
            raise RuntimeError("MongoConnection is not connected yet. Call await connect() first.")
        return self._client[self.db][key]
