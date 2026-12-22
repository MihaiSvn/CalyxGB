import subprocess
import time
from pathlib import Path

from launcher.db.repository import GameRepository

def launch_game(
        repo: GameRepository,
        sha1: str,
        rom_path: Path,
        emulator_cmd: list[str] | None = None,
) -> int :
    """Launch the emulator for the given ROM and record play duration."""

    if not rom_path.exists():
        raise FileNotFoundError(f"ROM not found: {rom_path}")

    cmd = (emulator_cmd or ["sameboy"]) + [str(rom_path)]

    start = time.monotonic()

    subprocess.run(cmd,check=False) #check=false so python doesn't throw execeptions if the emulator exits with a code != 0 (like if i close the window). this way, the code always reaches the record_play function

    duration_seconds = int(time.monotonic() - start)

    repo.record_play(sha1,duration_seconds)
    return duration_seconds