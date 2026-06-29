"""Runs in the background and counts active time, so it knows when to start a break."""

import threading
import time


class Scheduler:
    """Counts active time in the background and decides when a break should happen."""

    def __init__(self, settings, on_break_due):
        """Set up the scheduler with its settings and the function to call when a break is due."""
        self._on_break_due =        on_break_due
        self._settings =            settings
        self._active_since_short =  0
        self._running =             False
        self._thread =              None

    def start(self):
        """Start counting time in the background."""
        self._running   = True
        self._thread    = threading.Thread(target=self._loop, daemon=True, name="Scheduler")
        self._thread.start()

    def stop(self):
        """Stop counting time."""
        self._running = False

    def _loop(self):
        """Run once every second in the background, and check if a break is due."""
        while self._running:
            time.sleep(1)

            self._active_since_short += 1
            short_interval_seconds = self._settings["short_break_interval_minutes"] * 60

            if self._active_since_short >= short_interval_seconds:
                self._active_since_short = 0
                self._on_break_due()
