from __future__ import annotations

from pathlib import Path

from tl_pipeline.models.normalized_models import NormalizedLetterRecord
from tl_pipeline.storage.files import write_csv


def export_csv(records: list[NormalizedLetterRecord], output_path: Path) -> None:
    rows = []
    for record in records:
        row = record.model_dump(mode="json")
        row["recipient_names"] = "; ".join(record.recipient_names)
        row["parse_warnings"] = "; ".join(record.parse_warnings)
        rows.append(row)
    write_csv(output_path, rows)
