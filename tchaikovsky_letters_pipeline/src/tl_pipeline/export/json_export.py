from __future__ import annotations

from pathlib import Path

from tl_pipeline.models.normalized_models import NormalizedLetterRecord
from tl_pipeline.storage.files import write_json


def export_json(records: list[NormalizedLetterRecord], output_path: Path) -> None:
    write_json(output_path, [record.model_dump(mode="json") for record in records])
