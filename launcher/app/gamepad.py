"""Reads the console buttons that the input daemon writes to a FIFO."""
import os
from datetime import timedelta

import slint

FIFO_PATH = "/tmp/btn_input_fifo"

class GamepadReader:
    def __init__(self, on_code) -> None:
        self._on_code = on_code
        self._fd = None
        self._timer = slint.Timer()
        self._timer.start(slint.TimerMode.Repeated, timedelta(milliseconds=20), self._poll)

    def _poll(self) -> None:
        try:
            if self._fd is None:
                # Non-blocking, so the UI never waits for the daemon
                self._fd = os.open(FIFO_PATH, os.O_RDONLY | os.O_NONBLOCK)
            data = os.read(self._fd,64)
        except (FileNotFoundError, BlockingIOError):
            return # No daemon (on a PC) or no new button presses
        for code in data.decode("ascii", errors="ignore"):
            self._on_code(code)