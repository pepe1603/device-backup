"""Validación de archivos y rutas."""

import hashlib
from pathlib import Path
from typing import List, Optional, Set

from src.models.device import FileInfo
from src.utils.helpers import get_free_space


class Validator:
    """Valida archivos y operaciones de backup."""

    def __init__(self, verify_checksum: bool = False):
        self.verify_checksum = verify_checksum

    def validate_source(self, source: Path) -> tuple[bool, str]:
        if not source.exists():
            return False, f"La ruta no existe: {source}"
        if not source.is_dir():
            return False, f"La ruta no es un directorio: {source}"
        try:
            list(source.iterdir())
        except PermissionError:
            return False, f"Sin permisos de lectura: {source}"
        return True, "OK"

    def validate_destination(self, dest: Path) -> tuple[bool, str]:
        try:
            dest.mkdir(parents=True, exist_ok=True)
        except PermissionError:
            return False, f"Sin permisos de escritura en: {dest}"
        except OSError as e:
            return False, f"Error al crear directorio: {e}"
        return True, "OK"

    def validate_disk_space(
        self, dest: Path, files: List[FileInfo]
    ) -> tuple[bool, str]:
        total_needed = sum(f.size for f in files if not f.is_dir)
        free = get_free_space(dest)
        if free < total_needed:
            needed_gb = total_needed / (1024**3)
            free_gb = free / (1024**3)
            return False, (
                f"Espacio insuficiente. Necesario: {needed_gb:.2f} GB, "
                f"Disponible: {free_gb:.2f} GB"
            )
        return True, "OK"

    def validate_file_list(self, files: List[FileInfo]) -> tuple[List[FileInfo], List[str]]:
        valid = []
        errors = []
        for f in files:
            if f.is_dir:
                valid.append(f)
                continue
            if not f.path.exists():
                errors.append(f"Archivo no encontrado: {f.path}")
                continue
            if f.size == 0:
                errors.append(f"Archivo vacío: {f.path}")
                continue
            valid.append(f)
        return valid, errors

    def checksum_file(self, path: Path) -> str:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()

    def verify_copy(self, source: Path, dest: Path) -> bool:
        if not self.verify_checksum:
            return True
        try:
            src_hash = self.checksum_file(source)
            dst_hash = self.checksum_file(dest)
            return src_hash == dst_hash
        except (OSError, ValueError):
            return False

    def filter_selected(
        self,
        all_files: List[FileInfo],
        selected_paths: List[Path],
    ) -> List[FileInfo]:
        selected_set = {Path(p).resolve() for p in selected_paths}
        result = []
        for f in all_files:
            resolved = f.path.resolve()
            if resolved in selected_set:
                result.append(f)
            else:
                for sel in selected_set:
                    try:
                        resolved.relative_to(sel)
                        result.append(f)
                        break
                    except ValueError:
                        continue
        return result
