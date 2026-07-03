"""Reads and saves the app's settings to a file on disk."""

import json
import os

DEFAULTS = {
    # Short breaks
    "short_break_interval_minutes":         20,  # 20 minutes
    "short_break_duration_seconds":         20,  # 20 seconds
    "short_break_message":                  "SHORT BREAK",
    "notify_short_break_enabled":           True,
    "notify_before_short_break_seconds":    30,  # 30 seconds

    # Long breaks
    "long_break_every":                     3,  # every 3rd break is a long one
    "long_break_duration_seconds":          300,  # 5 minutes
    "long_break_message":                   "LONG BREAK",
    "notify_long_break_enabled":            True,
    "notify_before_long_break_seconds":     30,  # 30 seconds

    # Idle detection
    "idle_detection_enabled":               True,
    "idle_threshold_seconds":               60,  # 1 minute
    "idle_reset_threshold_seconds":         300,  # 5 minutes

    # Behavior
    "sound_enabled":                        True,
    "strict_mode_enabled":                  False,

    "theme":                                "dark",
    "break_screen_theme":                   "dark",
}


def _settings_directory():
    """Return the folder where the settings file should live."""
    appdata = os.getenv("APPDATA")
    return os.path.join(appdata, "EyeRestReminder")


def _settings_path():
    """Return the full path to the settings file."""
    return os.path.join(_settings_directory(), "settings.json")


def load():
    """Read settings from disk. Fill in any missing values with the defaults."""
    path = _settings_path()
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}

    return {**DEFAULTS, **data}


def save(settings):
    """Save settings to disk in a safe way, so the file is never left half-written."""
    directory = _settings_directory()
    os.makedirs(directory, exist_ok=True)
    path = _settings_path()

    temporary_path = path + ".tmp"
    with open(temporary_path, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=2)

    os.replace(temporary_path, path)
