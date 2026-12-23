from pathlib import Path
from launcher import runner
from launcher.db.repository import GameRepository


def test_launch_game_records_play_time(tmp_path: Path, monkeypatch) -> None:
    rom = tmp_path / "tetris.gb"
    rom.write_bytes(b"fake")

    repo = GameRepository(db_path=tmp_path / "test.db")
    repo.upsert_game({"sha1": "aaa111", "rom_path": str(rom), "official_name": "Tetris"})

    called_cmd = {}

    class FakeProcess:
        def wait(self) -> int:
            return 0

    def fake_popen(cmd, stderr=None):
        called_cmd["cmd"] = cmd
        return FakeProcess()

    ticks = iter([100.0, 145.0])  # 45 seconds session
    monkeypatch.setattr(runner.subprocess, "Popen", fake_popen)
    monkeypatch.setattr(runner.time, "monotonic", lambda: next(ticks))

    elapsed, return_code = runner.launch_game(repo, "aaa111", rom, emulator_cmd=["my_emu"])

    assert called_cmd["cmd"] == ["my_emu", str(rom)]
    assert elapsed == 45
    assert return_code == 0