from dataclasses import asdict
import json
import threading
from pymongo import UpdateOne

from common.interface import Repository

from typing import Dict, List, Optional, Any, Union
from database.mongo import MongoConnection
from database.factory.repository import RepositoryFactory
from models.stats import PlayerStats
from models.database.enums import DatabaseType
from common.encoder.json_encoder import AdvancedEncoder


@RepositoryFactory.register(DatabaseType.MONGODB)
class MongoRepository(Repository):
    def __init__(self, connection: MongoConnection, collection: str = "stats"):
        super().__init__()
        self.collection = connection[collection]

    def encode(self, obj: Any) -> str:
        """desealizer a object data"""
        return json.loads(json.dumps(obj, cls=AdvancedEncoder))

    def add(self, **data: object) -> None:
        self.collection.insert_one(data)

    def get(self, id: str, default: Union[Any, dict] = None):
        # check cache...
        if id in self._cache:
            # print(f'Get in Cache -> {id}')
            # print(self.get_cache(id))
            return self._cache.get(id)

        data = self.collection.find_one({"_id": id})  # find in db
        if data is None:
            if default is None:
                return
            data = self.encode(default)
            self.default(id, default)

        self._cache[id] = data
        # print(self.get_cache(id))

        return data

    def default(self, id: str, default):
        if default:
            data = self.encode(default)
            self.collection.update_one({"_id": id}, {"$setOnInsert": data}, upsert=True)
            self._cache[id] = data

    def find(self, **kwargs) -> list:
        return list(self.collection.find(kwargs))

    def batch(self, stats_data: List[PlayerStats]) -> None:

        operation = [
            UpdateOne(
                {"_id": stats._id},
                {
                    "$inc": {
                        "kills": stats.kills,
                        "score": stats.score,
                        "deaths": stats.deaths,
                        "matches": stats.matches,
                    },
                    "$set": {
                        "name": stats.name,
                        "last_time": stats.last_time,
                    },
                },
                upsert=True,
            )
            for stats in stats_data
        ]
        if operation:
            self.collection.bulk_write(operation, ordered=False)

        for stats in stats_data:
            cache = self._cache.get(stats._id)
            if cache is None:
                continue
            stats.update_cache(cache)

        # print(f'Update cache for {len(self._cache)} Players.\n')

    def update(self, id: str, data: Any, final: Optional[bool] = False) -> None:
        self._cache[id] = data
        if final:
            self.collection.update_one({"_id": id}, {"$set": self.encode(data)})

    def delete(self, id: str):
        self._cache.pop(id, None)
        self.collection.delete_one({"_id": id})

    def leave(self, id: str) -> None:
        data = self._cache.pop(id, None)
        if data is None:
            return
        doc = data
        threading.Thread(target=self._save, args=(id, doc), daemon=True).start()

    def _save(self, id: str, data: dict):
        self.collection.update_one({"_id": id}, {"$set": data}, upsert=True)
        # print(f'saving data... to {id}: \n{data}')

    def flush(self):
        items = list(self._cache.items())
        self._cache.clear()
        for id, data in items:
            self._save(id, data)
