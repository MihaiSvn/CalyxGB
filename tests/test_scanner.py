from pathlib import Path
from types import SimpleNamespace

from launcher.db.repository import GameRepository
from launcher.metadata import scanner


def fake_header(title: str) -> SimpleNamespace:
    return SimpleNamespace(
        title=title,
        has_battery=False,
        cgb_support="DMG Only",
        mbc_name="ROM ONLY",
        rom_size_bytes=32 * 1024,
        ram_size_bytes=0,
        licensee_code="0x00",
    )


def test_scan_folder_indexes_homebrew_without_crash(tmp_path: Path, monkeypatch) -> None:
    roms_dir = tmp_path / "roms"
    roms_dir.mkdir()
    rom_file = roms_dir / "my_homebrew.gb"
    rom_file.write_bytes(b"fake rom data")

    repo = GameRepository(db_path=tmp_path / "test.db")

    # Mock header parser so we don't need a full valid GB header
    monkeypatch.setattr(
        scanner,
        "parse_rom_header",
        lambda path: fake_header("HOMEBREW"),
    )

    scanner.scan_folder(roms_dir, repo=repo)

    games = repo.get_all_games()
    assert len(games) == 1
    assert games[0]["official_name"] == "my_homebrew"
    assert games[0]["internal_title"] == "HOMEBREW"
    assert games[0]["mbc_name"] == "ROM ONLY"
    assert games[0]["cover_path"] is None
    assert games[0]["screenshot_path"] is None


def test_scan_folder_fetches_media_once_and_skips_existing(
    tmp_path: Path, monkeypatch
) -> None:
    roms_dir = tmp_path / "roms"
    covers_dir = tmp_path / "covers"
    shots_dir = tmp_path / "shots"
    roms_dir.mkdir()
    covers_dir.mkdir()
    shots_dir.mkdir()

    rom_file = roms_dir / "tetris.gb"
    rom_file.write_bytes(b"tetris bytes")
    sha1 = scanner.compute_sha1(rom_file)

    repo = GameRepository(db_path=tmp_path / "test.db")
    repo.import_catalog({sha1: "Tetris (World)"})

    calls = {"cover": 0, "shot": 0}

    def fake_cover(name: str) -> bytes:
        calls["cover"] += 1
        return b"\x89PNG\r\n\x1a\nfake-cover"

    def fake_shot(name: str) -> bytes:
        calls["shot"] += 1
        return b"\x89PNG\r\n\x1a\nfake-shot"

    monkeypatch.setattr(scanner, "COVERS_DIR", covers_dir)
    monkeypatch.setattr(scanner, "SCREENSHOTS_DIR", shots_dir)
    monkeypatch.setattr(scanner, "fetch_cover_bytes", fake_cover)
    monkeypatch.setattr(scanner, "fetch_screenshot_bytes", fake_shot)
    monkeypatch.setattr(
        scanner,
        "parse_rom_header",
        lambda path: fake_header("TETRIS"),
    )

    # First scan: fetches once and indexes
    scanner.scan_folder(roms_dir, repo=repo)
    assert calls == {"cover": 1, "shot": 1}
    assert (covers_dir / f"{sha1}.png").exists()
    assert (shots_dir / f"{sha1}.png").exists()

    # Second scan: skips already indexed game completely
    scanner.scan_folder(roms_dir, repo=repo)
    assert calls == {"cover": 1, "shot": 1}