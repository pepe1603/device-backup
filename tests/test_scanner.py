"""Tests para el modulo scanner."""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.scanner import FileScanner


def test_scanner_creation():
    scanner = FileScanner()
    assert scanner.max_depth == 5


def test_scanner_custom_depth():
    scanner = FileScanner(max_depth=3)
    assert scanner.max_depth == 3


def test_scan_empty_directory():
    with tempfile.TemporaryDirectory() as tmpdir:
        scanner = FileScanner()
        files = scanner.scan_directory(Path(tmpdir))
        assert files == []


def test_scan_with_files():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        (tmpdir / "test.txt").write_text("hello")
        (tmpdir / "test.jpg").write_bytes(b"\xff\xd8\xff")
        (tmpdir / "subdir").mkdir()
        (tmpdir / "subdir" / "nested.txt").write_text("world")

        scanner = FileScanner()
        files = scanner.scan_directory(tmpdir)
        assert len(files) == 4
        regular = [f for f in files if not f.is_dir]
        dirs = [f for f in files if f.is_dir]
        assert len(regular) == 3
        assert len(dirs) == 1


def test_scan_with_filter():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        (tmpdir / "test.txt").write_text("hello")
        (tmpdir / "test.jpg").write_bytes(b"\xff\xd8\xff")
        (tmpdir / "test.png").write_bytes(b"\x89PNG")

        scanner = FileScanner()
        files = scanner.scan_directory(
            tmpdir, filter_exts={".jpg", ".png"}
        )
        regular = [f for f in files if not f.is_dir]
        assert len(regular) == 2


def test_scan_max_depth():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        d1 = tmpdir / "level1"
        d2 = d1 / "level2"
        d3 = d2 / "level3"
        d4 = d3 / "level4"
        d4.mkdir(parents=True)
        (d4 / "deep.txt").write_text("deep")

        scanner = FileScanner(max_depth=2)
        files = scanner.scan_directory(tmpdir)
        deep_files = [f for f in files if f.path.name == "deep.txt"]
        assert len(deep_files) == 0


def test_get_stats():
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        (tmpdir / "a.txt").write_text("hello")
        (tmpdir / "b.txt").write_text("world")
        (tmpdir / "sub").mkdir()

        scanner = FileScanner()
        files = scanner.scan_directory(tmpdir)
        stats = scanner.get_stats(files)
        assert stats["total_files"] == 2
        assert stats["total_dirs"] == 1
        assert stats["total_size"] > 0


def test_filter_by_extension():
    scanner = FileScanner()
    from src.models.device import FileInfo
    files = [
        FileInfo(path=Path("a.txt"), size=100, extension=".txt"),
        FileInfo(path=Path("b.jpg"), size=200, extension=".jpg"),
        FileInfo(path=Path("c.png"), size=300, extension=".png"),
    ]
    filtered = scanner.filter_by_extension(files, {".jpg", ".png"})
    assert len(filtered) == 2


def test_filter_by_name_pattern():
    scanner = FileScanner()
    from src.models.device import FileInfo
    files = [
        FileInfo(path=Path("photo_001.jpg"), size=100, extension=".jpg"),
        FileInfo(path=Path("document.pdf"), size=200, extension=".pdf"),
        FileInfo(path=Path("photo_002.jpg"), size=300, extension=".jpg"),
    ]
    filtered = scanner.filter_by_name_pattern(files, "photo")
    assert len(filtered) == 2
