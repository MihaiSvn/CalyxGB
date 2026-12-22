from pathlib import Path
import pytest

from launcher.db.repository import GameRepository


@pytest.fixture
def repo(tmp_path: Path) -> GameRepository:
    return GameRepository(db_path=tmp_path / "test_library.db")


def test_catalog_import_and_lookup_case_insensitive(repo: GameRepository) -> None:
    assert repo.is_catalog_empty() is True

    count = repo.import_catalog({"ABC123": "Tetris (World)"})
    assert count == 1
    assert repo.is_catalog_empty() is False
    assert repo.lookup_official_name("abc123") == "Tetris (World)"
    assert repo.lookup_official_name("nonexistent") is None


def test_upsert_preserves_stats_and_existing_media(repo: GameRepository) -> None:
    repo.upsert_game({
        "sha1": "aaa111",
        "rom_path": "/roms/tetris.gb",
        "internal_title": "TETRIS",
        "official_name": "Tetris (World)",
        "has_battery": False,
        "cover_path": "/covers/aaa111.png",
        "screenshot_path": "/shots/aaa111.png",
    })
    repo.record_play("aaa111", duration_seconds=120)

    # Rescan where cover/screenshot come back as None
    repo.upsert_game({
        "sha1": "aaa111",
        "rom_path": "/new_roms/tetris.gb",
        "internal_title": "TETRIS",
        "official_name": "Tetris (World)",
        "has_battery": False,
        "cover_path": None,
        "screenshot_path": None,
    })

    game = repo.get_game("aaa111")
    assert game is not None
    assert game["rom_path"] == "/new_roms/tetris.gb"
    assert game["cover_path"] == "/covers/aaa111.png"
    assert game["screenshot_path"] == "/shots/aaa111.png"
    assert game["play_count"] == 1
    assert game["total_play_time"] == 120


def test_record_play_accumulates_and_ignores_negative(repo: GameRepository) -> None:
    repo.upsert_game({
        "sha1": "bbb222",
        "rom_path": "/roms/zelda.gb",
        "internal_title": "ZELDA",
        "official_name": "Link's Awakening",
        "has_battery": True,
    })

    repo.record_play("bbb222", duration_seconds=300)
    repo.record_play("bbb222", duration_seconds=-50)  # clamped to 0

    game = repo.get_game("bbb222")
    assert game is not None
    assert game["play_count"] == 2
    assert game["total_play_time"] == 300
    assert game["last_played"] is not None


def test_get_all_games_sorting_and_delete(repo: GameRepository) -> None:
    repo.upsert_game({
        "sha1": "111",
        "rom_path": "/roms/z.gb",
        "official_name": "Zelda",
    })
    repo.upsert_game({
        "sha1": "222",
        "rom_path": "/roms/a.gb",
        "official_name": None,
        "internal_title": "ALLEYWAY",
    })

    games = repo.get_all_games()
    assert [g["sha1"] for g in games] == ["222", "111"]

    repo.delete_game("222")
    assert repo.game_exists("222") is False
    assert len(repo.get_all_games()) == 1