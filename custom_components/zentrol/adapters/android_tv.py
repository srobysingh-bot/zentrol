"""Android TV adapter for Zentrol."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant

from ..helpers.errors import CommandNotSupported, DeviceUnavailable
from .base import BaseAdapter

_LOGGER = logging.getLogger(__name__)

# Android TV key event mapping (same ADB keycodes, different entity domain)
ADB_KEY_MAP: dict[str, str] = {
    "power": "KEYCODE_POWER",
    "power_on": "KEYCODE_WAKEUP",
    "power_off": "KEYCODE_SLEEP",
    "volume_up": "KEYCODE_VOLUME_UP",
    "volume_down": "KEYCODE_VOLUME_DOWN",
    "mute": "KEYCODE_VOLUME_MUTE",
    "home": "KEYCODE_HOME",
    "back": "KEYCODE_BACK",
    "up": "KEYCODE_DPAD_UP",
    "down": "KEYCODE_DPAD_DOWN",
    "left": "KEYCODE_DPAD_LEFT",
    "right": "KEYCODE_DPAD_RIGHT",
    "select": "KEYCODE_DPAD_CENTER",
    "menu": "KEYCODE_MENU",
    "play": "KEYCODE_MEDIA_PLAY",
    "pause": "KEYCODE_MEDIA_PAUSE",
    "play_pause": "KEYCODE_MEDIA_PLAY_PAUSE",
    "stop": "KEYCODE_MEDIA_STOP",
    "rewind": "KEYCODE_MEDIA_REWIND",
    "fast_forward": "KEYCODE_MEDIA_FAST_FORWARD",
    "next": "KEYCODE_MEDIA_NEXT",
    "previous": "KEYCODE_MEDIA_PREVIOUS",
    "settings": "KEYCODE_SETTINGS",
    "sleep": "KEYCODE_SLEEP",
    "notifications": "KEYCODE_NOTIFICATION",
}

APP_INTENTS: dict[str, str] = {
    "netflix": "com.netflix.ninja/.MainActivity",
    "youtube": "com.google.android.youtube.tv/com.google.android.apps.youtube.tv.activity.ShellActivity",
    "prime_video": "com.amazon.avod/.playback.PlaybackActivity",
    "disney_plus": "com.disney.disneyplus/com.bamtechmedia.dominguez.main.MainActivity",
    "spotify": "com.spotify.tv.android/.SpotifyTVActivity",
    "plex": "com.plexapp.android/.activity.SplashActivity",
    "kodi": "org.xbmc.kodi/.Splash",
}


class AndroidTVAdapter(BaseAdapter):
    """Adapter for Android TV devices via ADB."""

    capabilities = {
        "power": True,
        "volume": True,
        "mute": True,
        "navigation": True,
        "media_controls": True,
        "apps": True,
        "text_input": True,
        "source_select": False,
    }

    supported_commands = set(ADB_KEY_MAP.keys()) | set(APP_INTENTS.keys())

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        """Initialize Android TV adapter."""
        super().__init__(hass, config)
        self._entity_id: str = config.get("entity_id", "")
        self._host: str = config.get("host", "")

    async def connect(self) -> bool:
        """Verify the underlying entity is available."""
        state = self.hass.states.get(self._entity_id)
        if state is None:
            self._available = False
            return False
        self._available = state.state != "unavailable"
        return self._available

    async def disconnect(self) -> None:
        """No persistent connection to close."""
        self._available = False

    def translate(self, command: str) -> dict[str, Any]:
        """Translate universal command to ADB key event."""
        command_lower = command.strip().lower()

        if command_lower in APP_INTENTS:
            return {"type": "app_launch", "intent": APP_INTENTS[command_lower]}

        if command_lower not in ADB_KEY_MAP:
            raise CommandNotSupported(
                f"Command '{command}' not supported by Android TV adapter"
            )
        return {"type": "key_event", "key": ADB_KEY_MAP[command_lower]}

    async def execute(self, translated_command: dict[str, Any]) -> bool:
        """Execute via HA androidtv integration."""
        if not self._available:
            raise DeviceUnavailable("Android TV device is not available")

        cmd_type = translated_command.get("type")
        try:
            if cmd_type == "key_event":
                adb_command = f"input keyevent {translated_command['key']}"
            elif cmd_type == "app_launch":
                adb_command = f"am start -n {translated_command['intent']}"
            else:
                return False

            await self.hass.services.async_call(
                "androidtv",
                "adb_command",
                {"entity_id": self._entity_id, "command": adb_command},
                blocking=True,
            )
            return True
        except Exception:
            _LOGGER.exception("Failed to execute ADB command on Android TV")
            return False

    async def launch_app(self, app_id: str) -> bool:
        """Launch an app by package name or known alias."""
        intent = APP_INTENTS.get(app_id.lower())
        if intent:
            adb_command = f"am start -n {intent}"
        else:
            adb_command = f"monkey -p {app_id} -c android.intent.category.LAUNCHER 1"

        try:
            await self.hass.services.async_call(
                "androidtv",
                "adb_command",
                {"entity_id": self._entity_id, "command": adb_command},
                blocking=True,
            )
            return True
        except Exception:
            _LOGGER.exception("Failed to launch app: %s", app_id)
            return False

    async def get_state(self) -> dict[str, Any]:
        """Get current state from HA entity."""
        state = self.hass.states.get(self._entity_id)
        if state is None:
            return {"power": "off", "available": False}

        return {
            "power": "on" if state.state not in ("off", "standby", "unavailable") else "off",
            "available": state.state != "unavailable",
            "source": state.attributes.get("app_id", ""),
            "app_name": state.attributes.get("app_name", ""),
            "state": state.state,
        }
