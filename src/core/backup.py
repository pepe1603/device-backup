"""Logica principal de backup/copiado."""

import shutil
import time
import zipfile
from pathlib import Path
from typing import Callable, List, Optional

from rich.console import Console
from rich.progress import (
    BarColumn,
    DownloadColumn,
    Progress,
    TextColumn,
    TimeRemainingColumn,
    TransferSpeedColumn,
)

from src.models.device import BackupSession, DeviceInfo, FileInfo
from src.core.scanner import FileScanner
from src.core.validator import Validator


class BackupManager:
    """Gestiona operaciones de backup de dispositivos extraibles."""

    def __init__(self, console: Console, *, verify_checksum: bool = False):
        self.console = console
        self.scanner = FileScanner()
        self.validator = Validator(verify_checksum=verify_checksum)

    def backup_full(
        self,
        device: DeviceInfo,
        dest: Path,
        *,
        use_zip: bool = False,
        on_progress: Optional[Callable] = None,
    ) -> BackupSession:
        source = device.mount_point
        valid, msg = self.validator.validate_source(source)
        if not valid:
            return BackupSession(
                device_label=device.label,
                device_drive=device.drive,
                source_path=str(source),
                dest_path=str(dest),
                status="failed",
            )

        session = BackupSession(
            device_label=device.label,
            device_drive=device.drive,
            source_path=str(source),
            dest_path=str(dest),
            status="scanning",
        )

        files = self.scanner.scan_directory(source, recursive=True)
        valid_files, errors = self.validator.validate_file_list(files)
        dirs = [f for f in valid_files if f.is_dir]
        regular = [f for f in valid_files if not f.is_dir]

        session.total_files = len(regular)
        session.total_bytes = sum(f.size for f in regular)

        valid_space, space_msg = self.validator.validate_disk_space(dest, regular)
        if not valid_space:
            session.status = "failed"
            return session

        session.status = "copying"
        if use_zip:
            return self._zip_files(session, source, dest, regular, on_progress)
        return self._copy_files(session, source, dest, regular, dirs, on_progress)

    def backup_selective(
        self,
        device: DeviceInfo,
        dest: Path,
        selected_paths: List[Path],
        *,
        use_zip: bool = False,
        on_progress: Optional[Callable] = None,
    ) -> BackupSession:
        source = device.mount_point
        session = BackupSession(
            device_label=device.label,
            device_drive=device.drive,
            source_path=str(source),
            dest_path=str(dest),
            status="scanning",
        )

        all_files = self.scanner.scan_directory(source, recursive=True)
        selected = self.validator.filter_selected(all_files, selected_paths)
        valid_files, errors = self.validator.validate_file_list(selected)
        dirs = [f for f in valid_files if f.is_dir]
        regular = [f for f in valid_files if not f.is_dir]

        session.total_files = len(regular)
        session.total_bytes = sum(f.size for f in regular)

        valid_space, _ = self.validator.validate_disk_space(dest, regular)
        if not valid_space:
            session.status = "failed"
            return session

        session.status = "copying"
        if use_zip:
            return self._zip_files(session, source, dest, regular, on_progress)
        return self._copy_files(session, source, dest, regular, dirs, on_progress)

    def backup_filtered(
        self,
        device: DeviceInfo,
        dest: Path,
        filter_exts: set,
        *,
        use_zip: bool = False,
        on_progress: Optional[Callable] = None,
    ) -> BackupSession:
        source = device.mount_point
        session = BackupSession(
            device_label=device.label,
            device_drive=device.drive,
            source_path=str(source),
            dest_path=str(dest),
            status="scanning",
        )

        files = self.scanner.scan_directory(
            source, recursive=True, filter_exts=filter_exts
        )
        valid_files, errors = self.validator.validate_file_list(files)
        dirs = [f for f in valid_files if f.is_dir]
        regular = [f for f in valid_files if not f.is_dir]

        session.total_files = len(regular)
        session.total_bytes = sum(f.size for f in regular)

        valid_space, _ = self.validator.validate_disk_space(dest, regular)
        if not valid_space:
            session.status = "failed"
            return session

        session.status = "copying"
        if use_zip:
            return self._zip_files(session, source, dest, regular, on_progress)
        return self._copy_files(session, source, dest, regular, dirs, on_progress)

    def _copy_files(
        self,
        session: BackupSession,
        source: Path,
        dest: Path,
        files: List[FileInfo],
        dirs: List[FileInfo],
        on_progress: Optional[Callable] = None,
    ) -> BackupSession:
        source = Path(source).resolve()

        for d in dirs:
            try:
                rel = d.path.resolve().relative_to(source)
                target = dest / rel
                target.mkdir(parents=True, exist_ok=True)
            except (OSError, ValueError):
                continue

        with Progress(
            TextColumn("[bold blue]{task.description}[/bold blue]"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            DownloadColumn(),
            TransferSpeedColumn(),
            TimeRemainingColumn(),
            console=self.console,
        ) as progress:
            task = progress.add_task("Copiando...", total=session.total_bytes)

            for f in files:
                try:
                    rel = f.path.resolve().relative_to(source)
                    target = dest / rel
                    target.parent.mkdir(parents=True, exist_ok=True)

                    shutil.copy2(f.path, target)
                    session.copied_files += 1
                    session.copied_bytes += f.size
                    progress.update(task, advance=f.size)

                    if on_progress:
                        on_progress(session.copied_files, session.total_files, f.path.name)

                except (OSError, shutil.Error):
                    session.failed_files += 1
                    continue

        session.mark_complete()
        return session

    def _zip_files(
        self,
        session: BackupSession,
        source: Path,
        dest: Path,
        files: List[FileInfo],
        on_progress: Optional[Callable] = None,
    ) -> BackupSession:
        source = Path(source).resolve()
        from datetime import datetime
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_name = f"{session.device_label}_{stamp}.zip"
        zip_path = dest / zip_name

        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            with Progress(
                TextColumn("[bold blue]{task.description}[/bold blue]"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                DownloadColumn(),
                TransferSpeedColumn(),
                TimeRemainingColumn(),
                console=self.console,
            ) as progress:
                task = progress.add_task("Comprimiendo...", total=session.total_bytes)

                for f in files:
                    try:
                        arcname = str(f.path.resolve().relative_to(source))
                        zf.write(f.path, arcname)
                        session.copied_files += 1
                        session.copied_bytes += f.size
                        progress.update(task, advance=f.size)

                        if on_progress:
                            on_progress(session.copied_files, session.total_files, f.path.name)

                    except (OSError, zipfile.BadZipFile):
                        session.failed_files += 1
                        continue

        session.dest_path = str(zip_path)
        session.mark_complete()
        return session
