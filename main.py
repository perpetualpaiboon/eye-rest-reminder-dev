"""This is the file that starts the app. It loads the settings and starts the scheduler."""

import time

import settings_store
from scheduler import Scheduler


def on_break_due():
    """Called by the scheduler when it's time for a break."""
    print("Time for a short break")


def main():
    """Start the app: load settings and start the scheduler."""
    settings = settings_store.load()

    scheduler = Scheduler(settings, on_break_due)
    scheduler.start()

    while True:
        time.sleep(1)


if __name__ == "__main__":
    main()
