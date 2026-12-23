from dataclasses import dataclass, field
from datetime import datetime

from models.inventory import Inventory


@dataclass
class PlayerStats:
    _id: str
    name: str = ""
    kills: int = 0
    score: int = 0
    deaths: int = 0
    matches: int = 0
    last_time: str = ""

    def update_cache(self, cached: dict) -> None:
        cached["kills"] += self.kills
        cached["score"] += self.score
        cached["deaths"] += self.deaths
        cached["matches"] += self.matches
        cached["name"] = self.name
        cached["last_time"] = self.last_time
