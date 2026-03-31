from __future__ import annotations

from pathlib import Path
from typing import Any

from tl_pipeline.storage.files import read_json, write_json


class JsonStateStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {}
        data = read_json(self.path)
        return data if isinstance(data, dict) else {}

    def save(self, payload: dict[str, Any]) -> None:
        write_json(self.path, payload)
