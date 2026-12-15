"""Atomic JSON writes and non-destructive migration of the old data layout."""

import json
import os
import shutil
import tempfile
from pathlib import Path


def save_json(path: str | Path, value) -> None:
    """Replace a JSON file only after its complete contents have been written."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as stream:
            temporary = Path(stream.name)
            json.dump(value, stream, indent=2, ensure_ascii=False)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def initialize_data(base_dir: Path | None = None, data_dir: Path | None = None) -> None:
    """Copy legacy files on startup, leaving originals and newer data untouched."""
    from dobby.config import BASE_DIR, DATA_DIR

    base_dir = Path(base_dir) if base_dir is not None else BASE_DIR
    data_dir = Path(data_dir) if data_dir is not None else DATA_DIR
    data_dir.mkdir(parents=True, exist_ok=True)
    for name in ("todo.json", "user_memory.json", "workflows.json"):
        old, new = base_dir / name, data_dir / name
        if old.is_file() and not new.exists():
            shutil.copy2(old, new)
