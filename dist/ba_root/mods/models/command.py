from __future__ import annotations
from typing import Callable, List, Optional, Dict, Tuple
from dataclasses import dataclass
from enum import StrEnum, auto
from typing import TYPE_CHECKING
from models.role import Role
import bascenev1 as bs

if TYPE_CHECKING:
    from models.player import PlayerClient


class CommandCategory(StrEnum):
    ECONOMY = auto()
    FUN = auto()
    MANAGEMENT = auto()
    USER = auto()


@dataclass
class CommandContext:
    command: str
    args: List
    display_name: str
    client_id: int
    player: Optional["PlayerClient"] = None
    session: Optional["bs.Session"] = None
    activity: Optional["bs.Activity"] = None
    account_id: Optional[str] = None
