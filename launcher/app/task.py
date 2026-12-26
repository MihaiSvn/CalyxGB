import threading
from datetime import timedelta

import slint


class BackgroundTask:
    def __init__(self, on_tick, on_done) -> None:
        self.busy = False
        self._on_tick = on_tick
        self._on_done = on_done
        self._finished = threading.Event()
        self._timer = slint.Timer()
        self._timer.start(slint.TimerMode.Repeated, timedelta(milliseconds=100), self._poll)

    def start(self, work) -> None:
        self.busy = True
        threading.Thread(target=self._run, args=(work,), daemon=True).start()

    def _run(self, work) -> None:
        try:
            work()
        except Exception as err:
            print(f"[scan] {err}")
        finally:
            self._finished.set()

    def _poll(self) -> None:
        if not self.busy:
            return
        self._on_tick()
        if self._finished.is_set():
            self._finished.clear()
            self.busy = False
            self._on_done()