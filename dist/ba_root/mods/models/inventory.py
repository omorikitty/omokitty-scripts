from dataclasses import dataclass, field


@dataclass
class Inventory:
    slots: int = 5
    coins: int = 0
    items: dict = field(default_factory=dict)
