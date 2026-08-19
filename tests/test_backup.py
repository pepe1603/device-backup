"""Tests para el modulo backup."""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.backup import BackupManager
from src.core.validator import Validator
from src.models.device import DeviceInfo, FileInfo, BackupSession
from rich.console import Console


def test_validator_source_valid():
    with tempfile.TemporaryDirectory() as tmpdir:
        validator = Validator()
        valid, msg = validator.validate_source(Path(tmpdir))
        assert valid is True
        assert msg == "OK"


def test_validator_source_not_exists():
    validator = Validator()
    valid, msg = validator.validate_source(Path("/nonexistent/path"))
    assert valid is False


def test_validator_dest_valid():
    with tempfile.TemporaryDirectory() as tmpdir:
        dest = Path(tmpdir) / "new_folder"
        validator = Validator()
        valid, msg = validator.validate_destination(dest)
        assert valid is True
        assert dest.exists()


def test_validator_file_list():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        (tmpdir / "file1.txt").write_text("hello")
        (tmpdir / "file2.txt").write_text("world")

        validator = Validator()
        files = [
            FileInfo(path=tmpdir / "file1.txt", size=5, extension=".txt"),
            FileInfo(path=tmpdir / "file2.txt", size=5, extension=".txt"),
        ]
        valid, errors = validator.validate_file_list(files)
        assert len(valid) == 2
        assert len(errors) == 0


def test_validator_file_list_missing():
    validator = Validator()
    files = [
        FileInfo(path=Path("/nonexistent/file.txt"), size=100, extension=".txt"),
    ]
    valid, errors = validator.validate_file_list(files)
    assert len(valid) == 0
    assert len(errors) == 1


def test_backup_session_model():
    session = BackupSession(
        device_label="USB",
        device_drive="E:\\",
        source_path="E:\\",
        dest_path="/backups/USB",
    )
    assert session.status == "pending"
    assert session.progress_percent == 0.0
    assert session.is_complete is False


def test_backup_session_complete():
    session = BackupSession(
        device_label="USB",
        device_drive="E:\\",
        source_path="E:\\",
        dest_path="/backups/USB",
        total_files=10,
        copied_files=10,
    )
    session.mark_complete()
    assert session.status == "completed"
    assert session.is_complete is True
    assert session.finished_at is not None


def test_backup_manager_creation():
    console = Console()
    manager = BackupManager(console)
    assert manager.scanner is not None
    assert manager.validator is not None
