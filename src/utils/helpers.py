"""Utilidades generales."""

import os
import shutil
from pathlib import Path
from typing import Optional


def format_size(size_bytes: Optional[int]) -> str:
    if size_bytes is None:
        return "N/A"
    size = float(size_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} TB"


def format_speed(bytes_per_second: float) -> str:
    size = float(bytes_per_second)
    for unit in ("B/s", "KB/s", "MB/s", "GB/s"):
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} TB/s"


def format_duration(seconds: Optional[float]) -> str:
    if seconds is None:
        return "N/A"
    total = int(seconds)
    minutes, secs = divmod(total, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def sanitize_filename(name: str) -> str:
    invalid = '<>:"/\\|?*'
    cleaned = "".join("_" if c in invalid else c for c in name)
    return cleaned.strip().strip(".")


def unique_path(path: Path) -> Path:
    if not path.exists():
        return path
    counter = 1
    while True:
        candidate = path.with_name(f"{path.stem}_{counter}{path.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def get_drive_letter() -> Optional[str]:
    return os.environ.get("HOMEDRIVE", "C:")


def get_free_space(path: Path) -> int:
    try:
        usage = shutil.disk_usage(path)
        return usage.free
    except (OSError, ValueError):
        return 0


def get_total_space(path: Path) -> int:
    try:
        usage = shutil.disk_usage(path)
        return usage.total
    except (OSError, ValueError):
        return 0


def is_valid_dest(dest: Path, required_bytes: int = 0) -> bool:
    if not dest.exists():
        return False
    free = get_free_space(dest)
    if required_bytes > 0 and free < required_bytes:
        return False
    return True
