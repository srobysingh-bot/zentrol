"""Fire TV adapter for Zentrol — translates commands to ADB key events."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant

from ..helpers.errors import CommandNotSupported, DeviceUnavailable
from .base import BaseAdapter

_LOGGER = logging.getLogger(__name__)

# ADB key event mapping for Fire TV
ADB_KEY_MAP: dict[str, str] = {
    # Power
    "power": "KEYCODE_POWER",
    "power_on": "KEYCODE_WAKEUP",
    "power_off": "KEYCODE_SLEEP",
    # Volume
    "volume_up": "KEYCODE_VOLUME_UP",
    "volume_down": "KEYCODE_VOLUME_DOWN",
    "mute": "KEYCODE_VOLUME_MUTE",
    # Navigation
    "home": "KEYCODE_HOME",
    "back": "KEYCODE_BACK",
    "up": "KEYCODE_DPAD_UP",
    "down": "KEYCODE_DPAD_DOWN",
    "left": "KEYCODE_DPAD_LEFT",
    "right": "KEYCODE_DPAD_RIGHT",
    "select": "KEYCODE_DPAD_CENTER",
    "menu": "KEYCODE_MENU",
    # Media
    "play": "KEYCODE_MEDIA_PLAY",
    "pause": "KEYCODE_MEDIA_PAUSE",
    "play_pause": "KEYCODE_MEDIA_PLAY_PAUSE",
    "stop": "KEYCODE_MEDIA_STOP",
    "rewind": "KEYCODE_MEDIA_REWIND",
    "fast_forward": "KEYCODE_MEDIA_FAST_FORWARD",
    "next": "KEYCODE_MEDIA_NEXT",
    "previous": "KEYCODE_MEDIA_PREVIOUS",
    # System
    "settings": "KEYCODE_SETTINGS",
    "sleep": "KEYCODE_SLEEP",
    "notifications": "KEYCODE_NOTIFICATION",
}

# App launch intents for Fire TV
APP_INTENTS: dict[str, str] = {
    "netflix": "com.netflix.ninja/.MainActivity",
    "youtube": "com.amazon.firetv.youtube/dev.nicl.nicl.MainActivity",
    "prime_video": "com.amazon.avod/.playback.PlaybackActivity",
    "disney_plus": "com.disney.disneyplus/com.bamtechmedia.dominguez.main.MainActivity",
    "spotify": "com.spotify.tv.android/.SpotifyTVActivity",
    "plex": "com.plexapp.android/.activity.SplashActivity",
    "kodi": "org.xbmc.kodi/.Splash",
}


class FireTVAdapter(BaseAdapter):
    """Adapter for Amazon Fire TV devices via ADB.

    Delegates actual ADB execution to the HA androidtv/firetv integration
    entity, using its media_player services.
    """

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
        """Initialize Fire TV adapter."""
        super().__init__(hass, config)
        self._entity_id: str = config.get("entity_id", "")
        self._host: str = config.get("host", "")
        self._state: dict[str, Any] = {}

    async def connect(self) -> bool:
        """Verify the underlying entity is available."""
        state = self.hass.states.get(self._entity_id)
        if state is None:
            _LOGGER.error("Entity %s not found", self._entity_id)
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

        # Check if it's an app command
        if command_lower in APP_INTENTS:
            return {
                "type": "app_launch",
                "intent": APP_INTENTS[command_lower],
            }

        # Check standard key map
        if command_lower not in ADB_KEY_MAP:
            raise CommandNotSupported(
                f"Command '{command}' is not supported by Fire TV adapter"
            )

        return {
            "type": "key_event",
            "key": ADB_KEY_MAP[command_lower],
        }

    async def execute(self, translated_command: dict[str, Any]) -> bool:
        """Execute via HA androidtv integration's ADB command service."""
        if not self._available:
            raise DeviceUnavailable("Fire TV device is not available")

        cmd_type = translated_command.get("type")

        try:
            if cmd_type == "key_event":
                key = translated_command["key"]
                adb_command = f"input keyevent {key}"
                await self.hass.services.async_call(
                    "androidtv",
                    "adb_command",
                    {
                        "entity_id": self._entity_id,
                        "command": adb_command,
                    },
                    blocking=True,
                )
            elif cmd_type == "app_launch":
                intent = translated_command["intent"]
                adb_command = f"am start -n {intent}"
                await self.hass.services.async_call(
                    "androidtv",
                    "adb_command",
                    {
                        "entity_id": self._entity_id,
                        "command": adb_command,
                    },
                    blocking=True,
                )
            else:
                _LOGGER.error("Unknown command type: %s", cmd_type)
                return False

            return True

        except Exception:
            _LOGGER.exception("Failed to execute ADB command")
            return False

    async def launch_app(self, app_id: str) -> bool:
        """Launch an app by package name or known alias."""
        # Check known aliases first
        intent = APP_INTENTS.get(app_id.lower())
        if intent:
            adb_command = f"am start -n {intent}"
        else:
            # Try launching by package name directly
            adb_command = (
                f"monkey -p {app_id} -c android.intent.category.LAUNCHER 1"
            )

        try:
            await self.hass.services.async_call(
                "androidtv",
                "adb_command",
                {
                    "entity_id": self._entity_id,
                    "command": adb_command,
                },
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
