from dataclasses import asdict, dataclass, field
import json
from typing import Any, Dict, List, Optional
from enum import StrEnum
from common import event
from common.config.config_loader import ConfigFactory
from pathlib import Path
from common.json_handler import JsonHandle
import babase

store = None


class CategoryItem(StrEnum):
    """Category Items"""

    ALL = "all"
    EFFECTS = "effects"
    SKIN = "skin"
    PET = "pet"
    PERKS = "perks"


@dataclass
class StoreItem:
    """Items Store Data"""

    name: str
    price: int

    description: str = ""
    category: CategoryItem = CategoryItem.EFFECTS
    stock: int = -1
    custom: Dict = field(default_factory=dict)

    def __post_init__(self):
        if self.price < 0:
            raise ValueError("price cannot be negative")

        if not self.name.strip():
            raise ValueError("Name must not be empty")


class HandleInventoryItem(list):
    """Inventory Item Storage"""

    def available(self):
        return [item.name for item in self]

    def category(self, category) -> "HandleInventoryItem":
        return HandleInventoryItem([item for item in self if item.category == category])

    def price(self, name: str):
        return next(item.price for item in self if item.name == name)

    def name(self, name: str):
        return next(item for item in self if item.name == name)

    def prices(self):
        return [item.price for item in self]


class Store:
    """Store Item Storage"""

    def __init__(self, name: str, items: HandleInventoryItem) -> None:
        self.name = name
        self._items = items

    def add(self, item: "StoreItem"):
        self._items.append(item)

    def category(self, category: CategoryItem):
        return self._items.category(category)

    def getprice(self, name: str):
        return self._items.price(name)

    def getitem(self, name: str):
        return self._items.name(name)

    def allprices(self):
        return self._items.prices()

    # def batch(self, items: List[StoreItem]) -> dict:
    #     added = []  # succes item added
    #     failed = []  # item failed

    #     for item in items:
    #         try:
    #             self.add(item)
    #             added.append(item)
    #         except ValueError as e:
    #             failed.append({"item": item.name, "error": str(e)})
    #     result = {
    #         "added": added,
    #         "failed": failed,
    #         "total": len(items),
    #         "add_count": len(added),
    #         "fail_count": len(failed),
    #     }
    #     event.notify("add_item_store", result)
    #     return result


def boostrap() -> None:
    """Initializate shop setup"""
    from efro.terminal import Clr

    global shop
    config = ConfigFactory.get("config.toml", section="shop")
    path = Path(babase.app.env.python_directory_user + config["path"])

    file = JsonHandle(file_path=path)

    if not path.is_file():
        # print("boostrap file data...")
        file.boostrap({"items": []})
        # print(f"json file has been created: {path}")

    data = file.load()

    items = data["items"]
    items = [StoreItem(**item) for item in items]
    store = Store(name=config["name"], items=HandleInventoryItem(items))


boostrap()
