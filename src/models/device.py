"""Modelos de datos para dispositivos y sesiones de backup."""

from datetime import datetime
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field


class DeviceInfo(BaseModel):
    """Información de un dispositivo extraíble detectado."""
    drive: str = Field(..., description="Letra de unidad o punto de montaje")
    label: str = Field(default="Sin etiqueta", description="Etiqueta del volumen")
    fs_type: str = Field(default="Unknown", description="Tipo de sistema de archivos")
    total_space: int = Field(default=0, description="Espacio total en bytes")
    free_space: int = Field(default=0, description="Espacio libre en bytes")
    is_removable: bool = Field(default=True, description="Es dispositivo extraíble")

    @property
    def used_space(self) -> int:
        return self.total_space - self.free_space

    @property
    def usage_percent(self) -> float:
        if self.total_space == 0:
            return 0.0
        return (self.used_space / self.total_space) * 100

    @property
    def mount_point(self) -> Path:
        return Path(self.drive)


class FileInfo(BaseModel):
    """Información de un archivo escaneado."""
    path: Path
    size: int = 0
    modified: Optional[datetime] = None
    extension: str = ""
    is_dir: bool = False


class BackupSession(BaseModel):
    """Sesión de backup realizada."""
    device_label: str
    device_drive: str
    source_path: str
    dest_path: str
    total_files: int = 0
    copied_files: int = 0
    failed_files: int = 0
    total_bytes: int = 0
    copied_bytes: int = 0
    started_at: datetime = Field(default_factory=datetime.now)
    finished_at: Optional[datetime] = None
    status: str = "pending"

    @property
    def progress_percent(self) -> float:
        if self.total_files == 0:
            return 0.0
        return (self.copied_files / self.total_files) * 100

    @property
    def is_complete(self) -> bool:
        return self.status in ("completed", "failed", "cancelled")

    def mark_complete(self) -> None:
        self.status = "completed"
        self.finished_at = datetime.now()

    def mark_failed(self) -> None:
        self.status = "failed"
        self.finished_at = datetime.now()

    def mark_cancelled(self) -> None:
        self.status = "cancelled"
        self.finished_at = datetime.now()
