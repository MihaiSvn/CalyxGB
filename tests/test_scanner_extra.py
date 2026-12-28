from pathlib import Path
from types import SimpleNamespace

import pytest

from launcher.db.repository import GameRepository
from launcher.metadata import scanner
from launcher.utils.save_image_to_destination import save_image


@pytest.fixture
def repo(tmp_path: Path, monkeypatch) -> GameRepository:
    header = SimpleNamespace(
        title="T", has_battery=False, cgb_support="DMG Only", mbc_name="ROM ONLY",
        rom_size_bytes=32768, ram_size_bytes=0, licensee_code="01",
    )
    monkeypatch.setattr(scanner, "parse_rom_header", lambda path: header)
    monkeypatch.setattr(scanner, "COVERS_DIR", tmp_path / "covers")
    monkeypatch.setattr(scanner, "SCREENSHOTS_DIR", tmp_path / "shots")
    return GameRepository(db_path=tmp_path / "t.db")


def rom(folder: Path, name: str, data: bytes = b"rom") -> Path:
    path = folder / name
    path.write_bytes(data)
    return path


def test_moved_rom_updates_path(tmp_path: Path, repo) -> None:
    old = rom(tmp_path, "a.gb")
    assert scanner.scan_file(old, repo) is True
    new = old.rename(tmp_path / "moved.gb")
    assert scanner.scan_file(new, repo) is False  # not counted as added
    assert repo.get_all_games()[0]["rom_path"] == str(new)


def test_duplicate_keeps_original_path(tmp_path: Path, repo) -> None:
    first = rom(tmp_path, "a.gb")
    scanner.scan_file(first, repo)
    scanner.scan_file(rom(tmp_path, "copy.gb"), repo)
    games = repo.get_all_games()
    assert len(games) == 1 and games[0]["rom_path"] == str(first)


def test_report_and_uppercase_extension(tmp_path: Path, repo) -> None:
    folder = tmp_path / "roms"
    folder.mkdir()
    rom(folder, "GOOD.GB")
    rom(folder, "huge.gb", b"0" * (scanner.MAX_ROM_SIZE_BYTES + 1))
    rom(folder, "notes.txt")

    report = scanner.ScanReport()
    scanner.scan_files(scanner.find_roms(folder), repo, report)
    assert (report.total, report.done, report.added) == (2, 2, 1)
    assert report.failed == ["huge.gb: too large"]


def test_save_image_rejects_non_png(tmp_path: Path) -> None:
    assert save_image(b"not a png", tmp_path / "out", "x") is None
    assert not (tmp_path / "out").exists()