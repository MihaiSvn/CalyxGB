from pathlib import Path
from launcher import runner
from launcher.db.repository import GameRepository


def test_launch_game_records_play_time(tmp_path: Path, monkeypatch) -> None:
    rom = tmp_path / "tetris.gb"
    rom.write_bytes(b"fake")

    repo = GameRepository(db_path=tmp_path / "test.db")
    repo.upsert_game({"sha1": "aaa111", "rom_path": str(rom), "official_name": "Tetris"})

    called_cmd = {}

    def fake_run(cmd, check=False):
        called_cmd["cmd"] = cmd

    ticks = iter([100.0, 145.0])  # 45 seconds session
    monkeypatch.setattr(runner.subprocess, "run", fake_run)
    monkeypatch.setattr(runner.time, "monotonic", lambda: next(ticks))

    elapsed = runner.launch_game(repo, "aaa111", rom, emulator_cmd=["my_emu"])

    assert elapsed == 45
    assert called_cmd["cmd"] == ["my_emu", str(rom)]
    game = repo.get_game("aaa111")
    assert game is not None
    assert game["play_count"] == 1
    assert game["total_play_time"] == 45