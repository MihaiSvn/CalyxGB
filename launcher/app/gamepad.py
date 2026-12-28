"""Reads the console buttons that the input daemon writes to a FIFO."""
import os
from datetime import timedelta

import slint

FIFO_PATH = "/tmp/btn_input_fifo"

class GamepadReader:
    def __init__(self, on_code, is_paused) -> None:
        self._on_code = on_code
        self._fd = None
        self._timer = slint.Timer()
        self._timer.start(slint.TimerMode.Repeated, timedelta(milliseconds=20), self._poll)
        self._is_paused = is_paused
        self._was_paused = False

    def _poll(self) -> None:
        if self._is_paused(): # is a game running?
            self._was_paused = True # emulator is  reading the FIFO now
            return #leave every byte in FIFO for the emulator
        try:
            if self._fd is None:
                # Non-blocking, so the UI never waits for the daemon
                self._fd = os.open(FIFO_PATH, os.O_RDONLY | os.O_NONBLOCK)
            data = os.read(self._fd,64)
        except (FileNotFoundError, BlockingIOError):
            self._was_paused = False
            return # No daemon (on a PC) or no new button presses
        if self._was_paused: # first read after a game
            self._was_paused = False # drop presses left over from the game
            return 
        for code in data.decode("ascii", errors="ignore"):
            self._on_code(code)