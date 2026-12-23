import json
from pathlib import Path


class JsonHandle:
    def __init__(self, file_path: Path) -> None:
        self._file_path = file_path
        self._data = {}

    def boostrap(self, data: dict):
        # make a dir if not exists
        self._file_path.parent.mkdir(parents=True, exist_ok=True)
        self.write(data)

    def load(self):
        try:
            with self._file_path.open('r', encoding='utf-8') as f:
                self._data = json.load(f)
        except FileNotFoundError as e:
            raise e

        return self._data

    def write(self, data: dict) -> None:
        with self._file_path.open('w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
