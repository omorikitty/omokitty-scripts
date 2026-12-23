from abc import ABC
from enum import IntEnum
from typing import List


class Role(IntEnum):
    OWNER = 3
    ADMIN = 2
    VIP = 1
    USER = 0

    @classmethod
    def from_name(cls, name: str):
        try:
            return cls[name.upper()]
        except KeyError as e:
            raise e
