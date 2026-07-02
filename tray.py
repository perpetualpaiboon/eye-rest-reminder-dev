"""The icon and menu shown in the Windows system tray. Runs on its own
thread, so every action asks the main thread to do the work instead of
doing it directly.
"""

import os
import threading

import pystray
from PIL import Image

_ASSETS_DIRECTORY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


class TrayIcon:
    """The tray icon and its right-click menu."""

    def __init__(self, root, trigger_break_now, quit_app):
        """Set up the tray icon and its menu, and remember the functions to call for each action."""
        self._root =                root
        self._trigger_break_now =   trigger_break_now
        self._quit_app =            quit_app

        self._icon_normal = Image.open(os.path.join(_ASSETS_DIRECTORY, "icon.png"))

        self._icon = pystray.Icon(
            "EyeRestReminder",
            icon=   self._icon_normal,
            title=  "Eye Rest Reminder",
            menu=   self._build_menu(),
        )
        self._thread = None

    def _build_menu(self):
        """Build the right-click menu shown on the tray icon."""
        return pystray.Menu(
            pystray.MenuItem(
                "Take a break now",
                pystray.Menu(
                    pystray.MenuItem("Short break", lambda icon, item: self._on_break_now("short", icon, item)),
                    pystray.MenuItem("Long break",  lambda icon, item: self._on_break_now("long", icon, item)),
                ),
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quit", self._on_quit),
        )

    def start(self):
        """Start showing the tray icon, running in the background."""
        self._thread = threading.Thread(target=self._icon.run, daemon=True, name="TrayIcon")
        self._thread.start()

    def stop(self):
        """Remove the tray icon."""
        self._icon.stop()

    def notify(self, message, title=None):
        """Show a small pop-up notification near the tray icon, if the system supports it."""
        if not self._icon.HAS_NOTIFICATION:
            return
        self._icon.notify(message, title)

    def _on_break_now(self, break_kind, icon, item):
        """Handle the user choosing 'Short break' or 'Long break' from the menu."""
        self._root.after(0, self._trigger_break_now, break_kind)

    def _on_quit(self, icon, item):
        """Handle the user choosing 'Quit' from the menu."""
        self._root.after(0, self._quit_app)
