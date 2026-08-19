"""Menus interactivos para la interfaz CLI."""

from pathlib import Path
from typing import List, Optional

from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich.panel import Panel
from rich import box

from src.core.detector import DeviceDetector
from src.core.scanner import FileScanner
from src.core.backup import BackupManager
from src.core.history import HistoryService
from src.models.device import DeviceInfo, FileInfo
from src.ui.console import print_success, print_error, print_warning, print_info
from src.utils.helpers import format_size
from src.utils.paths import PathManager


class Menus:
    """Menus interactivos de la aplicacion."""

    def __init__(
        self,
        console: Console,
        paths: PathManager,
        detector: DeviceDetector,
        backup_manager: BackupManager,
        history: HistoryService,
    ):
        self.console = console
        self.paths = paths
        self.detector = detector
        self.backup = backup_manager
        self.history = history
        self.scanner = FileScanner(max_depth=paths.max_depth)

    def show_main_menu(self) -> None:
        table = Table(
            title="Menu Principal",
            box=box.ROUNDED,
            show_header=True,
            header_style="bold cyan",
        )
        table.add_column("Opcion", style="bold yellow", width=8)
        table.add_column("Descripcion", style="white")
        table.add_row("1", "Detectar dispositivos extraibles")
        table.add_row("2", "Backup completo de dispositivo")
        table.add_row("3", "Backup selectivo (elegir archivos)")
        table.add_row("4", "Backup con filtro por tipo")
        table.add_row("5", "Ver historial de backups")
        table.add_row("6", "Exportar historial")
        table.add_row("7", "Configuracion")
        table.add_row("0", "Salir")
        self.console.print(table)

    def detect_devices(self) -> None:
        print_info("Buscando dispositivos extraibles...")
        devices = self.detector.detect_removable()
        if not devices:
            print_warning("No se encontraron dispositivos extraibles conectados.")
            return
        table = Table(title="Dispositivos Detectados", box=box.ROUNDED)
        table.add_column("#", style="bold yellow", width=4)
        table.add_column("Unidad", style="cyan")
        table.add_column("Etiqueta", style="white")
        table.add_column("Sistema", style="dim")
        table.add_column("Espacio", style="green")
        table.add_column("Libre", style="bright_green")
        table.add_column("Usado", style="red")
        for i, dev in enumerate(devices, 1):
            table.add_row(
                str(i),
                dev.drive,
                dev.label,
                dev.fs_type,
                format_size(dev.total_space),
                format_size(dev.free_space),
                f"{dev.usage_percent:.1f}%",
            )
        self.console.print(table)

    def select_device(self) -> Optional[DeviceInfo]:
        devices = self.detector.detect_removable()
        if not devices:
            print_warning("No hay dispositivos conectados.")
            return None
        self.detect_devices()
        if len(devices) == 1:
            return devices[0]
        choice = Prompt.ask(
            "Seleccione dispositivo",
            choices=[str(i) for i in range(1, len(devices) + 1)],
            default="1",
        )
        return devices[int(choice) - 1]

    def select_dest(self) -> Optional[Path]:
        default = self.paths.output_dir
        custom = Prompt.ask(
            f"Destino del backup",
            default=str(default),
        )
        dest = Path(custom)
        dest.mkdir(parents=True, exist_ok=True)
        return dest

    def backup_full(self) -> None:
        device = self.select_device()
        if not device:
            return
        dest = self.select_dest()
        if not dest:
            return

        print_info(f"Iniciando backup completo de {device.label}...")
        session = self.backup.backup_full(device, dest)

        if session.status == "completed":
            self.history.add(session)
            print_success(
                f"Backup completado: {session.copied_files} archivos, "
                f"{format_size(session.copied_bytes)} copiados"
            )
        elif session.status == "failed":
            print_error("Backup fallido. Verifique el espacio y permisos.")

    def backup_selective(self) -> None:
        device = self.select_device()
        if not device:
            return

        print_info("Escaneando archivos del dispositivo...")
        files = self.scanner.scan_directory(device.mount_point, recursive=True)
        dirs = [f for f in files if f.is_dir]
        regular = [f for f in files if not f.is_dir]

        if not regular:
            print_warning("No se encontraron archivos en el dispositivo.")
            return

        table = Table(title="Archivos encontrados", box=box.ROUNDED)
        table.add_column("#", style="bold yellow", width=6)
        table.add_column("Nombre", style="cyan")
        table.add_column("Tamano", style="green")
        table.add_column("Tipo", style="dim")
        for i, f in enumerate(regular[:50], 1):
            table.add_row(
                str(i),
                f.path.name[:40],
                format_size(f.size),
                f.extension or "directorio",
            )
        if len(regular) > 50:
            table.add_row("...", f"y {len(regular) - 50} mas", "", "")
        self.console.print(table)

        selected_input = Prompt.ask(
            "Numeros de archivos a respaldar (separados por coma, vacio = todos)",
            default="",
        )
        selected_paths = []
        if selected_input.strip():
            indices = [int(x.strip()) for x in selected_input.split(",") if x.strip().isdigit()]
            for idx in indices:
                if 1 <= idx <= len(regular):
                    selected_paths.append(regular[idx - 1].path)

        if not selected_paths:
            selected_paths = [f.path for f in regular]

        dest = self.select_dest()
        if not dest:
            return

        session = self.backup.backup_selective(device, dest, selected_paths)
        if session.status == "completed":
            self.history.add(session)
            print_success(
                f"Backup selectivo completado: {session.copied_files} archivos"
            )
        else:
            print_error("Backup selectivo fallido.")

    def backup_filtered(self) -> None:
        device = self.select_device()
        if not device:
            return

        table = Table(title="Filtros disponibles", box=box.ROUNDED)
        table.add_column("Opcion", style="bold yellow", width=8)
        table.add_column("Tipo", style="cyan")
        table.add_row("1", "Imagenes (jpg, png, gif, bmp...)")
        table.add_row("2", "Videos (mp4, avi, mkv, mov...)")
        table.add_row("3", "Audio (mp3, wav, flac, aac...)")
        table.add_row("4", "Documentos (pdf, doc, xlsx...)")
        table.add_row("5", "Archivos comprimidos (zip, rar, 7z...)")
        table.add_row("6", "Codigo fuente (py, js, java...)")
        self.console.print(table)

        choice = Prompt.ask(
            "Seleccione filtro",
            choices=["1", "2", "3", "4", "5", "6"],
            default="1",
        )
        filter_map = {
            "1": self.scanner.IMAGE_EXTS,
            "2": self.scanner.VIDEO_EXTS,
            "3": self.scanner.AUDIO_EXTS,
            "4": self.scanner.DOC_EXTS,
            "5": self.scanner.ARCHIVE_EXTS,
            "6": self.scanner.CODE_EXTS,
        }
        filter_exts = filter_map.get(choice, self.scanner.IMAGE_EXTS)
        dest = self.select_dest()
        if not dest:
            return

        session = self.backup.backup_filtered(device, dest, filter_exts)
        if session.status == "completed":
            self.history.add(session)
            print_success(
                f"Backup filtrado completado: {session.copied_files} archivos"
            )
        else:
            print_error("Backup filtrado fallido.")

    def show_history(self) -> None:
        sessions = self.history.recent(20)
        if not sessions:
            print_warning("No hay backups en el historial.")
            return

        table = Table(title="Historial de Backups", box=box.ROUNDED)
        table.add_column("Fecha", style="cyan")
        table.add_column("Dispositivo", style="white")
        table.add_column("Estado", style="green")
        table.add_column("Archivos", style="yellow")
        table.add_column("Tamano", style="bright_green")
        for s in sessions:
            status_style = "green" if s.status == "completed" else "red"
            table.add_row(
                s.started_at.strftime("%Y-%m-%d %H:%M"),
                s.device_label,
                f"[{status_style}]{s.status}[/{status_style}]",
                f"{s.copied_files}/{s.total_files}",
                format_size(s.copied_bytes),
            )
        self.console.print(table)

    def export_history(self) -> None:
        if self.history.total() == 0:
            print_warning("No hay historial para exportar.")
            return

        fmt = Prompt.ask(
            "Formato de exportacion",
            choices=["md", "txt"],
            default="md",
        )
        output = self.paths.exports_dir / f"historial_backups.{fmt}"
        if fmt == "md":
            self.history.export_markdown(output)
        else:
            self.history.export_text(output)
        print_success(f"Historial exportado a: {output}")

    def settings_menu(self) -> None:
        table = Table(title="Configuracion", box=box.ROUNDED)
        table.add_column("Opcion", style="bold yellow", width=8)
        table.add_column("Setting", style="cyan")
        table.add_column("Valor", style="green")
        table.add_row("1", "Directorio de salida", str(self.paths.output_dir))
        table.add_row("2", "Usuario", self.paths.username)
        table.add_row("3", "Max. profundidad", str(self.paths.max_depth))
        table.add_row("4", "Verificar copia", str(self.paths.verify_copy))
        table.add_row("5", "Restablecer valores", "por defecto")
        self.console.print(table)

        choice = Prompt.ask("Seleccione opcion", choices=["1", "2", "3", "4", "5", "0"], default="0")
        if choice == "1":
            new_dir = Prompt.ask("Nuevo directorio", default=str(self.paths.output_dir))
            self.paths.output_dir = Path(new_dir)
            print_success(f"Directorio actualizado: {new_dir}")
        elif choice == "2":
            new_name = Prompt.ask("Nuevo nombre de usuario", default=self.paths.username)
            self.paths.username = new_name
            print_success(f"Usuario actualizado: {new_name}")
        elif choice == "3":
            new_depth = Prompt.ask("Max. profundidad", default=str(self.paths.max_depth))
            if new_depth.isdigit():
                self.paths.set("max_depth", int(new_depth))
                print_success(f"Profundidad actualizada: {new_depth}")
        elif choice == "4":
            current = self.paths.verify_copy
            new_val = not current
            self.paths.set("verify_checksum", new_val)
            print_success(f"Verificar copia: {new_val}")
        elif choice == "5":
            if Confirm.ask("Restablecer toda la configuracion?"):
                self.paths.reset_config()
                print_success("Configuracion restablecida.")
