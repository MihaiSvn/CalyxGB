from abc import ABC, abstractmethod
import subprocess
import time
from pathlib import Path

from launcher.db.repository import GameRepository


class EmulatorBackend(ABC):
    """Abstract base class for emulator execution backends."""

    @abstractmethod
    def launch(self, rom_path: Path, log_path: Path | None = None) -> tuple[int, int]:
        """Run a ROM and return (duration_seconds, return_code)."""


class SubprocessEmulatorBackend(EmulatorBackend):
    """Runs an external emulator binary via subprocess.Popen."""

    def __init__(self, emulator_cmd: list[str] | None = None) -> None:
        self.emulator_cmd = emulator_cmd or ["sameboy"]

    def launch(self, rom_path: Path, log_path: Path | None = None) -> tuple[int, int]:
        """Launch the emulator process, log stderr, and return (duration_s, return_code)."""
        if not rom_path.exists():
            raise FileNotFoundError(f"ROM not found: {rom_path}")

        cmd = self.emulator_cmd + [str(rom_path)]
        start = time.monotonic()

        try:
            if log_path is not None:
                log_path.parent.mkdir(parents=True, exist_ok=True)
                with open(log_path, "a", encoding="utf-8") as stderr_file:
                    stderr_file.write(f"\n--- Launch: {rom_path.name} ---\n")
                    stderr_file.flush()
                    proc = subprocess.Popen(cmd, stderr=stderr_file)
                    return_code = proc.wait()
                    status = "OK" if return_code == 0 else "ERROR"
                    stderr_file.write(f"--- Exit code: {return_code} ({status}) ---\n")
            else:
                proc = subprocess.Popen(cmd, stderr=subprocess.DEVNULL)
                return_code = proc.wait()
        except OSError as err:
            if log_path is not None:
                log_path.parent.mkdir(parents=True, exist_ok=True)
                with open(log_path, "a", encoding="utf-8") as stderr_file:
                    stderr_file.write(f"--- Launch FAILED: {err} ---\n")
            raise RuntimeError(f"Failed to launch emulator ({cmd[0]}): {err}") from err

        duration_seconds = int(time.monotonic() - start)
        return duration_seconds, return_code


def launch_game(
    repo: GameRepository,
    sha1: str,
    rom_path: Path,
    emulator_cmd: list[str] | None = None,
    log_path: Path | None = None,
    backend: EmulatorBackend | None = None,
) -> tuple[int, int]:
    """Launch a game using the given backend and record session stats in SQLite."""
    active_backend = backend or SubprocessEmulatorBackend(emulator_cmd=emulator_cmd)
    duration_seconds, return_code = active_backend.launch(rom_path, log_path=log_path)
    repo.record_play(sha1, duration_seconds)
    return duration_seconds, return_code