from enum import StrEnum, auto


class DatabaseType(StrEnum):
    MONGODB = auto()
    POSTGRE = auto()
    SQLITE = auto()
    MYSQL = auto()


class CollectionType(StrEnum):
    STATS = auto()
    BANS = auto()
    ROLES = auto()
    INVENTORY = auto()
