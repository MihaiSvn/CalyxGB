"""Runs the emulator in a background thread and reports when it exits."""
import threading
from datetime import timedelta
from pathlib import Path

import slint

from launcher.runner import launch_game
from launcher.app.config import load_command


class EmulatorSession:
    def __init__(self, repo, on_exit) -> None:
        self._repo = repo
        self._on_exit = on_exit
        self._exited = threading.Event()
        # Poll from the UI thread, because the worker must not touch the UI
        self._timer = slint.Timer()
        self._timer.start(
            slint.TimerMode.Repeated, timedelta(milliseconds=100), self._poll
        )

    def start(self, game: dict) -> None:
        threading.Thread(target=self._run, args=(game,), daemon=True).start()

    def _run(self, game: dict) -> None:
        try:
            duration_s, rc = launch_game(
                repo=self._repo,
                emulator_cmd=load_command("emulator","sameboy"),
                sha1=game["sha1"],
                rom_path=Path(game["rom_path"]),
                log_path=Path("logs/emulator.log"),
            )
            print(f"Exited with {rc} after {duration_s}s")
        except (FileNotFoundError, RuntimeError) as err:
            print(f"[launcher] {err}")
        finally:
            self._exited.set()

    def _poll(self) -> None:
        if self._exited.is_set():
            self._exited.clear()
            self._on_exit()