from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pathlib import Path
import tomllib, tomli_w
import json


class ConfigLoader(ABC):
    """Base class for all file loaders."""

    def __init__(self, path: str, section: Optional[str] = None) -> None:
        self.path = Path(__file__).parent.parent.parent / path
        self.section = section
        self._data: Optional[Dict[str, Any]] = None

    @abstractmethod
    def load(self) -> Dict[str, Any] | None:
        """Return a dict with the loaded file."""
        raise NotImplemented

    @abstractmethod
    def commit(self): ...

    def extract_data(self, raw):
        return raw.get(self.section, {}) if self.section else raw

    def _check_is_file_exists(self):
        if not self.path.is_file():
            raise FileNotFoundError(f"file not found - {self.path}")


class TomlConfigLoader(ConfigLoader):
    """Load file from a TOML file. Optionally extract a section."""

    def commit(self):
        """commit current data back to file preserving formatting."""
        if self._data is None:
            return

        if self.section:
            try:
                with open(self.path, "rb") as f:
                    raw = tomllib.load(f)
            except FileNotFoundError as e:
                raise e

            raw[self.section] = self._data
            data_to_save = raw
        else:
            data_to_save = self._data

        with open(self.path, "wb") as f:
            tomli_w.dump(data_to_save, f)

    def load(self) -> Dict[str, Any] | None:
        """Read TOML file. Returns the whole file or a specific section."""
        self._check_is_file_exists()
        if self._data is None:
            with open(self.path, "rb") as f:
                raw = tomllib.load(f)
            self._data = self.extract_data(raw)
        return self._data


class JsonConfigLoader(ConfigLoader):
    """Load file from a JSON file. Always requires a section key."""

    def load(self) -> Dict[str, Any]:
        """Read JSON file and return the value of the given section key."""
        self._check_is_file_exists()
        with open(self.path, "r") as f:
            raw = json.load(f)

        return self.extract_data(raw)

    def commit(self): ...


class ConfigFactory:
    @staticmethod
    def get(file: str, section: Optional[str] = None):
        mapping = {
            'json': JsonConfigLoader(file, section),
            'toml': TomlConfigLoader(file, section),
        }
        config = file.split('.', maxsplit=1)[1]
        return mapping[config].load()
