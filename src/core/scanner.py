"""Escaneo de archivos en dispositivos."""

import os
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Set

from src.models.device import FileInfo


class FileScanner:
    """Escanea archivos en un dispositivo o carpeta."""

    IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp", ".heic", ".heif"}
    VIDEO_EXTS = {".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v", ".3gp"}
    AUDIO_EXTS = {".mp3", ".wav", ".flac", ".aac", ".m4a", ".ogg", ".opus", ".aiff", ".wma"}
    DOC_EXTS = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".csv", ".rtf"}
    ARCHIVE_EXTS = {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"}
    CODE_EXTS = {".py", ".js", ".ts", ".html", ".css", ".java", ".cpp", ".c", ".rs", ".go"}

    ALL_FILTERS = {
        "imagenes": IMAGE_EXTS,
        "videos": VIDEO_EXTS,
        "audio": AUDIO_EXTS,
        "documentos": DOC_EXTS,
        "archivos": ARCHIVE_EXTS,
        "codigo": CODE_EXTS,
    }

    def __init__(self, max_depth: int = 5):
        self.max_depth = max_depth

    def scan_directory(
        self,
        root: Path,
        *,
        recursive: bool = True,
        filter_exts: Optional[Set[str]] = None,
        max_depth: Optional[int] = None,
    ) -> List[FileInfo]:
        depth_limit = max_depth if max_depth is not None else self.max_depth
        files = []
        root = Path(root).resolve()
        if not root.exists():
            return files
        self._scan_recursive(root, files, recursive, filter_exts, depth_limit, 0, root)
        return files

    def _scan_recursive(
        self,
        current: Path,
        results: List[FileInfo],
        recursive: bool,
        filter_exts: Optional[Set[str]],
        max_depth: int,
        current_depth: int,
        root: Path,
    ) -> None:
        if current_depth > max_depth:
            return
        try:
            entries = sorted(current.iterdir(), key=lambda e: (not e.is_dir(), e.name.lower()))
        except (PermissionError, OSError):
            return
        for entry in entries:
            if entry.name.startswith((".", "$RECYCLE")):
                continue
            try:
                stat = entry.stat()
                ext = entry.suffix.lower() if entry.is_file() else ""
                if filter_exts and ext not in filter_exts and not entry.is_dir():
                    continue
                if entry.is_file():
                    results.append(FileInfo(
                        path=entry,
                        size=stat.st_size,
                        modified=datetime.fromtimestamp(stat.st_mtime),
                        extension=ext,
                        is_dir=False,
                    ))
                elif entry.is_dir():
                    results.append(FileInfo(
                        path=entry,
                        size=0,
                        modified=datetime.fromtimestamp(stat.st_mtime),
                        extension="",
                        is_dir=True,
                    ))
                    if recursive:
                        self._scan_recursive(
                            entry, results, recursive, filter_exts,
                            max_depth, current_depth + 1, root,
                        )
            except (PermissionError, OSError):
                continue

    def get_stats(self, files: List[FileInfo]) -> dict:
        total_files = sum(1 for f in files if not f.is_dir)
        total_dirs = sum(1 for f in files if f.is_dir)
        total_size = sum(f.size for f in files if not f.is_dir)
        ext_counts = {}
        for f in files:
            if not f.is_dir and f.extension:
                ext_counts[f.extension] = ext_counts.get(f.extension, 0) + 1
        return {
            "total_files": total_files,
            "total_dirs": total_dirs,
            "total_size": total_size,
            "extensions": ext_counts,
        }

    def filter_by_extension(self, files: List[FileInfo], exts: Set[str]) -> List[FileInfo]:
        return [f for f in files if not f.is_dir and f.extension in exts]

    def filter_by_name_pattern(self, files: List[FileInfo], pattern: str) -> List[FileInfo]:
        pattern_lower = pattern.lower()
        return [f for f in files if pattern_lower in f.path.name.lower()]
