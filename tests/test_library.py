from pathlib import Path

from launcher.app.library import load_games, sort_games
from launcher.db.repository import GameRepository
from launcher.state import AppState, Screen, SortMode

GAMES = [
    {"display_title": "beta", "last_played": 100, "total_play_time": 5},
    {"display_title": "Alpha", "last_played": None, "total_play_time": None},
    {"display_title": "gamma", "last_played": 200, "total_play_time": 50},
]


def titles(mode: SortMode) -> list[str]:
    return [g["display_title"] for g in sort_games(GAMES, mode)]


def test_sort_modes() -> None:
    assert titles(SortMode.TITLE) == ["Alpha", "beta", "gamma"]
    assert titles(SortMode.RECENTLY_PLAYED) == ["gamma", "beta", "Alpha"]
    assert titles(SortMode.MOST_PLAYED) == ["gamma", "beta", "Alpha"]


def add_game(repo: GameRepository, sha1: str) -> None:
    repo.upsert_game({"sha1": sha1, "rom_path": f"/roms/{sha1}.gb", "display_title": sha1})


def test_full_library_is_not_limited_to_ten(tmp_path: Path) -> None:
    repo = GameRepository(db_path=tmp_path / "t.db")
    for i in range(15):
        add_game(repo, f"g{i:02}")

    state = AppState()
    assert len(load_games(repo, state)) == 10
    state.current_screen = Screen.FULL_LIBRARY
    state.open_screen(Screen.GAME_INFO)  # a modal must not change the result
    assert len(load_games(repo, state)) == 15


def test_played_games_come_before_new_ones(tmp_path: Path) -> None:
    repo = GameRepository(db_path=tmp_path / "t.db")
    add_game(repo, "played")
    repo.record_play("played", 60)
    add_game(repo, "new")
    assert [g["sha1"] for g in repo.get_recently_played()] == ["played", "new"]


def test_custom_art_survives_rescan_and_can_be_reset(tmp_path: Path) -> None:
    repo = GameRepository(db_path=tmp_path / "t.db")
    add_game(repo, "a")
    repo.set_custom_art("a", "custom_cover_path", Path("/art/a.png"))
    add_game(repo, "a")
    assert repo.get_game("a")["custom_cover_path"] is not None
    repo.reset_custom_art("a")
    assert repo.get_game("a")["custom_cover_path"] is None