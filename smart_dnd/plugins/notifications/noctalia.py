"""Noctalia Shell Notification / DND Plugin."""

from __future__ import annotations

import logging
import subprocess

from smart_dnd.host import host_argv, which_host
from smart_dnd.plugins.notifications.base import NotificationPlugin

logger = logging.getLogger(__name__)


class NoctaliaNotificationPlugin(NotificationPlugin):
    """Integrates with Noctalia's IPC for DND toggling."""

    plugin_id = "noctalia"
    name = "Noctalia Shell"
    description = "Controls Do Not Disturb via Noctalia's IPC."

    def __init__(self) -> None:
        self._bin = which_host("noctalia")
        if not self._bin:
            logger.warning("Noctalia binary not found in PATH.")

    def is_dnd_enabled(self) -> bool:
        if not self._bin:
            return False
        try:
            res = subprocess.run(
                host_argv([self._bin, "msg", "notification-dnd-status"]),
                capture_output=True,
                text=True,
                timeout=5,
            )
            return res.stdout.strip().lower() == "on"
        except Exception as e:
            logger.error("Failed querying Noctalia DND status: %s", e)
            return False

    def set_dnd(self, enabled: bool) -> bool:
        if not self._bin:
            return False
        cmd = "on" if enabled else "off"
        try:
            subprocess.run(
                host_argv([self._bin, "msg", "notification-dnd-set", cmd]),
                capture_output=True,
                text=True,
                check=True,
                timeout=5,
            )
            logger.info("Noctalia DND set to %s", cmd)
            return True
        except Exception as e:
            logger.error("Failed setting Noctalia DND (%s): %s", cmd, e)
            return False
