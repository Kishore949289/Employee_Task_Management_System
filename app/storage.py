import json
import os
import tempfile
from abc import ABC, abstractmethod
from pathlib import Path
from threading import RLock

class Repository(ABC):
    @abstractmethod
    def load(self, name):
        raise NotImplementedError

    @abstractmethod
    def save(self, name, records):
        raise NotImplementedError

class JsonRepository(Repository):
    def __init__(self, data_dir):
        self.__data_dir = Path(data_dir)
        self.__data_dir.mkdir(parents=True, exist_ok=True)
        self._lock = RLock()

    def _path(self, name):
        if name not in {"employees", "tasks", "users"}:
            raise ValueError("Unknown data collection.")
        return self.__data_dir / f"{name}.json"

    def load(self, name):
        path = self._path(name)
        with self._lock:
            if not path.exists():
                self.save(name, [])
                return []
            try:
                with path.open("r", encoding="utf-8") as file:
                    records = json.load(file)
                if not isinstance(records, list):
                    raise ValueError(f"{name}.json must contain a JSON list.")
                return records
            except json.JSONDecodeError as exc:
                raise ValueError(f"{name}.json contains invalid JSON.") from exc

    def save(self, name, records):
        path = self._path(name)
        with self._lock:
            fd, temp_name = tempfile.mkstemp(prefix=path.stem, suffix=".tmp", dir=self.__data_dir)
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as file:
                    json.dump(records, file, indent=2, ensure_ascii=False)
                    file.flush()
                    os.fsync(file.fileno())
                os.replace(temp_name, path)
            finally:
                if os.path.exists(temp_name):
                    os.remove(temp_name)

    def append(self, name, record):
        records = self.load(name)
        records.append(record)
        self.save(name, records)
        return record
