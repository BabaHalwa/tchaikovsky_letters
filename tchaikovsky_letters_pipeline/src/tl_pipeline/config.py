from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(slots=True)
class Settings:
    project_root: Path
    data_dir: Path
    raw_dir: Path
    parsed_dir: Path
    normalized_dir: Path
    exports_dir: Path
    review_dir: Path
    state_dir: Path
    base_url: str
    letters_path: str
    user_agent: str
    request_delay_seconds: float
    request_timeout_seconds: float
    max_retries: int

    @property
    def letters_url(self) -> str:
        return f"{self.base_url.rstrip('/')}{self.letters_path}"


def load_settings(project_root: Path | None = None) -> Settings:
    root = project_root or Path(__file__).resolve().parents[2]
    load_dotenv(root / ".env")
    data_dir = root / "data"
    state_dir = data_dir / "state"
    state_dir.mkdir(parents=True, exist_ok=True)
    return Settings(
        project_root=root,
        data_dir=data_dir,
        raw_dir=data_dir / "raw",
        parsed_dir=data_dir / "parsed",
        normalized_dir=data_dir / "normalized",
        exports_dir=data_dir / "exports",
        review_dir=data_dir / "review",
        state_dir=state_dir,
        base_url=os.getenv("TL_BASE_URL", "https://en.tchaikovsky-research.net"),
        letters_path=os.getenv("TL_LETTERS_PATH", "/pages/Letters"),
        user_agent=os.getenv(
            "TL_USER_AGENT",
            "tchaikovsky-letters-pipeline/0.1 (+offline preprocessing bot)",
        ),
        request_delay_seconds=float(os.getenv("TL_REQUEST_DELAY_SECONDS", "1.0")),
        request_timeout_seconds=float(os.getenv("TL_REQUEST_TIMEOUT_SECONDS", "30")),
        max_retries=int(os.getenv("TL_MAX_RETRIES", "3")),
    )
