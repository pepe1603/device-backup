"""Historial de backups realizados."""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from src.models.device import BackupSession


class HistoryService:
    """Gestiona el historial de sesiones de backup."""

    def __init__(self, history_file: Path):
        self.history_file = history_file
        self.sessions: List[BackupSession] = []
        self._load()

    def _load(self) -> None:
        if self.history_file.exists():
            try:
                data = json.loads(self.history_file.read_text(encoding="utf-8"))
                self.sessions = [BackupSession(**s) for s in data]
            except (json.JSONDecodeError, OSError):
                self.sessions = []
        else:
            self.sessions = []

    def _save(self) -> None:
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        data = [s.model_dump(mode="json") for s in self.sessions]
        self.history_file.write_text(
            json.dumps(data, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )

    def add(self, session: BackupSession) -> None:
        self.sessions.append(session)
        self._save()

    def total(self) -> int:
        return len(self.sessions)

    def total_files_backed_up(self) -> int:
        return sum(s.copied_files for s in self.sessions)

    def total_bytes_backed_up(self) -> int:
        return sum(s.copied_bytes for s in self.sessions)

    def recent(self, count: int = 10) -> List[BackupSession]:
        return list(reversed(self.sessions[-count:]))

    def get_by_device(self, device_label: str) -> List[BackupSession]:
        return [s for s in self.sessions if s.device_label == device_label]

    def export_markdown(self, output: Path) -> None:
        lines = ["# Historial de Backups\n"]
        lines.append(f"Total de sesiones: {self.total()}\n")
        lines.append(f"Archivos respaldados: {self.total_files_backed_up()}\n\n")
        for s in reversed(self.sessions):
            lines.append(f"## {s.device_label} - {s.started_at.strftime('%Y-%m-%d %H:%M')}\n")
            lines.append(f"- Estado: {s.status}")
            lines.append(f"- Archivos: {s.copied_files}/{s.total_files}")
            lines.append(f"- Fallidos: {s.failed_files}")
            lines.append(f"- Origen: {s.source_path}")
            lines.append(f"- Destino: {s.dest_path}")
            lines.append("")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text("\n".join(lines), encoding="utf-8")

    def export_text(self, output: Path) -> None:
        lines = ["HISTORIAL DE BACKUPS", "=" * 40, ""]
        lines.append(f"Total de sesiones: {self.total()}")
        lines.append(f"Archivos respaldados: {self.total_files_backed_up()}\n")
        for s in reversed(self.sessions):
            lines.append(f"--- {s.device_label} | {s.started_at.strftime('%Y-%m-%d %H:%M')} ---")
            lines.append(f"  Estado: {s.status}")
            lines.append(f"  Archivos: {s.copied_files}/{s.total_files}")
            lines.append(f"  Fallidos: {s.failed_files}")
            lines.append(f"  Origen: {s.source_path}")
            lines.append(f"  Destino: {s.dest_path}")
            lines.append("")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text("\n".join(lines), encoding="utf-8")
