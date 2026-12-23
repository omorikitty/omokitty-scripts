import bascenev1 as bs
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from bascenev1lib.actor.playerspaz import PlayerSpaz


class Effect(ABC):
    cache = dict()

    def __init__(self, custom: dict, spaz: "PlayerSpaz"):
        self._custom = custom
        self._spaz = spaz
        self.node = spaz.node

    def update(self, custom: dict): ...

    @abstractmethod
    def apply(self):
        raise NotImplementedError
