#!/usr/bin/env python3
"""
Device Backup (DB)
CLI multiplataforma para crear copias de seguridad de dispositivos extraibles.
"""

import sys
from pathlib import Path

root_dir = Path(__file__).parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from rich.console import Console
from rich.prompt import Prompt

from src.core.detector import DeviceDetector
from src.core.backup import BackupManager
from src.core.history import HistoryService
from src.ui.console import print_banner, print_entrance_banner, print_exit_banner
from src.ui.menus import Menus
from src.utils.paths import PathManager

APP_NAME = "Device Backup"
VERSION = "1.0.0"


class DeviceBackupApp:
    """Aplicacion principal de Device Backup."""

    def __init__(self):
        self.console = Console()
        self.paths = PathManager()
        self.detector = DeviceDetector()
        self.backup_manager = BackupManager(
            console=self.console,
            verify_checksum=self.paths.verify_copy,
        )
        self.history = HistoryService(self.paths.base_path / "history.json")
        self.menus = Menus(
            console=self.console,
            paths=self.paths,
            detector=self.detector,
            backup_manager=self.backup_manager,
            history=self.history,
        )
        self.running = True

    def bootstrap(self) -> None:
        print_entrance_banner(
            APP_NAME,
            VERSION,
            self.paths.username,
            env_name=self.paths.display_name,
            data_path=str(self.paths.base_path),
            total_backups=self.history.total(),
            target_console=self.console,
        )
        self.logger_info("Device Backup iniciado en %s", self.paths.display_name)

    def logger_info(self, msg: str, *args) -> None:
        log_file = self.paths.logs_dir / "device_backup.log"
        try:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            formatted = msg % args if args else msg
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(f"[{timestamp}] {formatted}\n")
        except Exception:
            pass

    def run(self) -> None:
        self.bootstrap()

        while self.running:
            print_banner(
                APP_NAME,
                VERSION,
                self.paths.username,
                self.paths.display_name,
                self.history.total(),
            )
            self.menus.show_main_menu()

            choice = Prompt.ask(
                "\nSeleccione una opcion",
                choices=["0", "1", "2", "3", "4", "5", "6", "7"],
                default="0",
            )

            actions = {
                "1": self.menus.detect_devices,
                "2": self.menus.backup_full,
                "3": self.menus.backup_selective,
                "4": self.menus.backup_filtered,
                "5": self.menus.show_history,
                "6": self.menus.export_history,
                "7": self.menus.settings_menu,
            }

            if choice == "0":
                print_exit_banner(
                    APP_NAME,
                    VERSION,
                    self.paths.username,
                    self.history.total(),
                    env_name=self.paths.display_name,
                    target_console=self.console,
                )
                self.running = False
            else:
                try:
                    actions[choice]()
                except KeyboardInterrupt:
                    self.console.print("\n[yellow]Operacion cancelada[/yellow]")
                except Exception as exc:
                    self.logger_info("Error en menu %s: %s", choice, str(exc))
                    self.console.print(f"\n[red]Error: {exc}[/red]")

            if self.running:
                Prompt.ask("\nPresione [bold]Enter[/bold] para continuar", default="")


def main() -> None:
    try:
        application = DeviceBackupApp()
        application.run()
    except KeyboardInterrupt:
        console = Console()
        console.print("\n[yellow]Aplicacion interrumpida por el usuario[/yellow]")
        sys.exit(0)
    except Exception as exc:
        console = Console()
        console.print(f"\n[red]Error fatal: {exc}[/red]")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
