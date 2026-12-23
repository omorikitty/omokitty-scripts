import logging
from typing import Optional

from database.factory.repository import RepositoryFactory
from database.factory.connection import ConnectionFactory
from common.config.config_loader import ConfigFactory
from common.interface import Repository
from models.database.enums import DatabaseType, CollectionType
from models.store import Store
import asyncio
import babase


class Repositories:
    inventory: Repository | None = None
    stats: Repository | None = None
    bans: Repository | None = None
    roles: Repository | None = None


async def _shutdown_database() -> None:
    try:
        RepositoryFactory.flush_all()
    except Exception as e:
        logging.warning(e)
    finally:
        ConnectionFactory.close_all()
        await asyncio.sleep(0.5)


def boostrap() -> None:
    babase.app.add_shutdown_task(_shutdown_database())
    config = ConfigFactory.get(file="config.toml", section="database")
    defaultdb = DatabaseType(config["default"])

    collections = {
        "stats": CollectionType.STATS,
        "bans": CollectionType.BANS,
        "roles": CollectionType.ROLES,
        "inventory": CollectionType.INVENTORY,
    }
    for attr, col_type in collections.items():
        repo = RepositoryFactory.create(defaultdb, col_type)
        setattr(Repositories, attr, repo)


boostrap()
