"""Gestión de rutas de la aplicación."""

import json
import os
import platform
from pathlib import Path
from typing import Optional
from enum import Enum

from platformdirs import user_config_dir

from src.utils.helpers import sanitize_filename


APP_NAME = "DeviceBackup"
APP_AUTHOR = "DB"


class EnvironmentType(Enum):
    TERMUX = "termux"
    WINDOWS = "windows"
    LINUX = "linux"
    MACOS = "macos"
    UNKNOWN = "unknown"


class PathManager:
    """Administra rutas de datos, configuración y salidas."""

    def __init__(self):
        self.env_type = self._detect_environment()
        self.base_path = self._resolve_base_path()
        self.config_path = self._resolve_config_path()
        self.config_file = self.config_path / "config.json"
        self._config: dict = {}
        self._load_config()
        self.ensure_directories()

    def _detect_environment(self) -> EnvironmentType:
        if "TERMUX_VERSION" in os.environ or Path("/data/data/com.termux").exists():
            return EnvironmentType.TERMUX
        system = platform.system().lower()
        if system == "windows":
            return EnvironmentType.WINDOWS
        if system == "darwin":
            return EnvironmentType.MACOS
        if system == "linux":
            return EnvironmentType.LINUX
        return EnvironmentType.UNKNOWN

    def _resolve_base_path(self) -> Path:
        if self.env_type == EnvironmentType.TERMUX:
            storage = Path("/storage/emulated/0")
            if storage.exists() and os.access(storage, os.W_OK):
                return storage / APP_NAME
            return Path.home() / APP_NAME
        return Path.home() / APP_NAME

    def _resolve_config_path(self) -> Path:
        if self.env_type == EnvironmentType.TERMUX:
            return Path.home() / ".config" / "device-backup"
        return Path(user_config_dir(APP_NAME, APP_AUTHOR))

    @property
    def display_name(self) -> str:
        names = {
            EnvironmentType.TERMUX: "Móvil (Termux/Android)",
            EnvironmentType.WINDOWS: "Computadora (Windows)",
            EnvironmentType.LINUX: "Computadora (Linux)",
            EnvironmentType.MACOS: "Computadora (macOS)",
            EnvironmentType.UNKNOWN: "Sistema desconocido",
        }
        return names[self.env_type]

    @property
    def is_mobile(self) -> bool:
        return self.env_type == EnvironmentType.TERMUX

    @property
    def backups_dir(self) -> Path:
        return self.base_path / "backups"

    @property
    def exports_dir(self) -> Path:
        return self.base_path / "exports"

    @property
    def logs_dir(self) -> Path:
        return self.base_path / "logs"

    def ensure_directories(self) -> None:
        self.base_path.mkdir(parents=True, exist_ok=True)
        self.config_path.mkdir(parents=True, exist_ok=True)
        self.backups_dir.mkdir(parents=True, exist_ok=True)
        self.exports_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)

    def _load_config(self) -> None:
        if self.config_file.exists():
            try:
                self._config = json.loads(self.config_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                self._config = {}
        else:
            self._config = {
                "output_dir": str(self.base_path / "backups"),
                "username": "Usuario",
                "report_format": "md",
                "max_depth": 5,
                "verify_copy": True,
            }
            self._save_config()

    def _save_config(self) -> None:
        self.config_path.mkdir(parents=True, exist_ok=True)
        self.config_file.write_text(
            json.dumps(self._config, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def get(self, key: str, default=None):
        return self._config.get(key, default)

    def set(self, key: str, value) -> None:
        self._config[key] = value
        self._save_config()

    def reset_config(self) -> None:
        self._config = {
            "output_dir": str(self.base_path / "backups"),
            "username": self._config.get("username", "Usuario"),
            "report_format": self._config.get("report_format", "md"),
            "max_depth": 5,
            "verify_copy": True,
        }
        self._save_config()
        self.ensure_directories()

    @property
    def username(self) -> str:
        return self._config.get("username", "Usuario")

    @username.setter
    def username(self, value: str) -> None:
        self.set("username", value)

    @property
    def output_dir(self) -> Path:
        custom = self._config.get("output_dir")
        if custom:
            return Path(custom)
        return self.backups_dir

    @output_dir.setter
    def output_dir(self, value: Path) -> None:
        self.set("output_dir", str(value))

    @property
    def max_depth(self) -> int:
        return int(self._config.get("max_depth", 5))

    @property
    def verify_copy(self) -> bool:
        return bool(self._config.get("verify_copy", True))

    @property
    def report_format(self) -> str:
        value = str(self._config.get("report_format", "md")).strip().lower()
        return "txt" if value in {"txt", "text", "plain"} else "md"

    def backup_session_dir(
        self,
        device_label: str,
        when: Optional[object] = None,
        *,
        create: bool = True,
    ) -> Path:
        from datetime import datetime
        stamp = (when or datetime.now()).strftime("%Y-%m-%d_%H%M%S")
        safe = sanitize_filename(device_label) or "USB"
        safe = safe.replace(" ", "_").strip("._") or "USB"
        session = self.output_dir / safe / stamp
        if create:
            session.mkdir(parents=True, exist_ok=True)
        return session
