"""Detección de dispositivos de almacenamiento."""

import os
import platform
import string
from pathlib import Path
from typing import List

from src.models.device import DeviceInfo
from src.utils.helpers import get_free_space, get_total_space


class DeviceDetector:
    """Detecta dispositivos de almacenamiento."""

    def __init__(self):
        self.system = platform.system().lower()

    def detect_removable(self) -> List[DeviceInfo]:
        if self.system == "windows":
            return self._detect_windows(only_removable=True)
        elif self.system == "linux":
            return self._detect_linux()
        elif self.system == "darwin":
            return self._detect_macos()
        return []

    def detect_all_drives(self) -> List[DeviceInfo]:
        if self.system == "windows":
            return self._detect_windows(only_removable=False)
        elif self.system == "linux":
            return self._detect_linux()
        elif self.system == "darwin":
            return self._detect_macos()
        return []

    def _detect_windows(self, only_removable: bool = True) -> List[DeviceInfo]:
        devices = []
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            for letter in string.ascii_uppercase:
                drive = Path(f"{letter}:\\")
                if not drive.exists():
                    continue
                try:
                    drive_type = kernel32.GetDriveTypeW(str(drive))
                    if only_removable and drive_type != 2:
                        continue
                    if not only_removable and drive_type not in (2, 3):
                        continue
                    total = get_total_space(drive)
                    free = get_free_space(drive)
                    if total == 0:
                        continue
                    label = self._get_windows_label(letter)
                    fs_type = self._get_windows_fs_type(letter)
                    devices.append(DeviceInfo(
                        drive=f"{letter}:\\",
                        label=label,
                        fs_type=fs_type,
                        total_space=total,
                        free_space=free,
                        is_removable=(drive_type == 2),
                    ))
                except (OSError, ValueError):
                    continue
        except Exception:
            pass
        return devices

    def _detect_linux(self) -> List[DeviceInfo]:
        devices = []
        media_path = Path("/media")
        mnt_path = Path("/mnt")
        for base in [media_path, mnt_path]:
            if not base.exists():
                continue
            try:
                for entry in base.iterdir():
                    if entry.is_dir() and any(entry.iterdir()):
                        total = get_total_space(entry)
                        free = get_free_space(entry)
                        devices.append(DeviceInfo(
                            drive=str(entry),
                            label=entry.name,
                            fs_type="unknown",
                            total_space=total,
                            free_space=free,
                            is_removable=True,
                        ))
            except (PermissionError, OSError):
                continue
        return devices

    def _detect_macos(self) -> List[DeviceInfo]:
        devices = []
        volumes_path = Path("/Volumes")
        if not volumes_path.exists():
            return devices
        try:
            for entry in volumes_path.iterdir():
                if entry.is_dir() and entry.name not in ("Macintosh HD",):
                    total = get_total_space(entry)
                    free = get_free_space(entry)
                    devices.append(DeviceInfo(
                        drive=str(entry),
                        label=entry.name,
                        fs_type="unknown",
                        total_space=total,
                        free_space=free,
                        is_removable=True,
                    ))
        except (PermissionError, OSError):
            pass
        return devices

    def _get_windows_label(self, letter: str) -> str:
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            buf = ctypes.create_unicode_buffer(256)
            kernel32.GetVolumeInformationW(
                f"{letter}:\\", buf, 256, None, None, None, None, 0
            )
            return buf.value or f"Unidad {letter}"
        except Exception:
            return f"Unidad {letter}"

    def _get_windows_fs_type(self, letter: str) -> str:
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            buf = ctypes.create_unicode_buffer(256)
            kernel32.GetVolumeInformationW(
                f"{letter}:\\", None, 0, None, None, None, buf, 256
            )
            return buf.value or "Unknown"
        except Exception:
            return "Unknown"

    def get_device_by_letter(self, letter: str) -> DeviceInfo | None:
        devices = self.detect_removable()
        for dev in devices:
            if dev.drive.upper().startswith(letter.upper()):
                return dev
        return None
