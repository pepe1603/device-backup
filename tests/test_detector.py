"""Tests para el modulo detector."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.detector import DeviceDetector
from src.models.device import DeviceInfo


def test_detector_creation():
    detector = DeviceDetector()
    assert detector.system in ("windows", "linux", "darwin")


def test_detect_removable_returns_list():
    detector = DeviceDetector()
    devices = detector.detect_removable()
    assert isinstance(devices, list)


def test_device_info_model():
    dev = DeviceInfo(
        drive="E:\\",
        label="USB Drive",
        fs_type="FAT32",
        total_space=8000000000,
        free_space=5000000000,
        is_removable=True,
    )
    assert dev.used_space == 3000000000
    assert dev.usage_percent == 37.5
    assert dev.mount_point == Path("E:\\")


def test_device_info_defaults():
    dev = DeviceInfo(drive="/dev/sdb1")
    assert dev.label == "Sin etiqueta"
    assert dev.fs_type == "Unknown"
    assert dev.total_space == 0
    assert dev.free_space == 0
    assert dev.is_removable is True
