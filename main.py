"""This is the file that starts the app. It loads the settings and starts the scheduler."""

import argparse
import time

import settings_store
from scheduler import Scheduler

_ACCELERATED_OVERRIDES = {
    "short_break_interval_minutes":         6 / 60,  # break every 6 seconds
    "idle_threshold_seconds":               5,
}


def _with_accelerated_overrides(settings, accelerate):
    """Return the settings as configured, or sped up for quick testing if --accelerate was used."""
    if not accelerate:
        return settings
    return {**settings, **_ACCELERATED_OVERRIDES}


def _parse_arguments():
    """Read the command-line flags the app was started with."""
    parser = argparse.ArgumentParser(description="Eye Rest Reminder")
    parser.add_argument(
        "--accelerate",
        action="store_true",
        help="Speed up break/idle timing to a few seconds for fast manual testing.",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Print scheduler status (active/idle, active-time count, idle duration) to the terminal every second.",
    )
    return parser.parse_args()


def print_tick_status(is_idle, idle_seconds, active_seconds):
    """Print one line to the terminal showing whether the user is active or idle right now."""
    scheduler_status = "idle" if is_idle else "active"
    if idle_seconds < 1:
        input_status = "input"
    else:
        input_status = f"no input for {idle_seconds:.0f}s"

    print(f"status: {scheduler_status} | {input_status} | active time: {active_seconds}s")


def on_break_due():
    """Called by the scheduler when it's time for a break."""
    print("Time for a short break")


def main():
    """Start the app: load settings and start the scheduler."""
    parsed_arguments    = _parse_arguments()
    accelerate          = parsed_arguments.accelerate
    debug               = parsed_arguments.debug

    settings = settings_store.load()

    scheduler = Scheduler(
        _with_accelerated_overrides(settings, accelerate),
        on_break_due,
        on_tick=print_tick_status if debug else None,
    )
    scheduler.start()

    while True:
        time.sleep(1)


if __name__ == "__main__":
    main()
