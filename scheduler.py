"""Runs in the background and counts active time, so it knows when to start a break."""

import threading
import time

from idle import get_idle_seconds


class Scheduler:
    """Counts active time in the background and decides when a break should happen."""

    def __init__(self, settings, on_break_due, on_tick=None):
        """Set up the scheduler with its starting settings and the functions to call when something happens."""
        self._on_break_due =        on_break_due
        self._on_tick =             on_tick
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

    def trigger_break_now(self):
        """Start a break right away, without waiting for the timer."""
        self._on_break_due()

    def _loop(self):
        """Run once every second in the background: check if idle, or due for a break."""
        while self._running:
            time.sleep(1)

            settings = self._settings
            idle_enabled = settings["idle_detection_enabled"]
            idle_seconds = get_idle_seconds()
            is_idle = idle_enabled and idle_seconds >= settings["idle_threshold_seconds"]

            if is_idle:
                if idle_seconds >= settings["idle_reset_threshold_seconds"]:
                    self._active_since_short = 0
                if self._on_tick:
                    self._on_tick(is_idle, idle_seconds, self._active_since_short)
                continue  # frozen while idle, the count doesn't advance (and resets once long enough)

            self._active_since_short += 1
            short_interval_seconds = settings["short_break_interval_minutes"] * 60
            break_is_due = self._active_since_short >= short_interval_seconds
            if break_is_due:
                self._active_since_short = 0

            if self._on_tick:
                self._on_tick(is_idle, idle_seconds, self._active_since_short)

            if break_is_due:
                self._on_break_due()
