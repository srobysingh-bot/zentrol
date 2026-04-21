"""Samsung TV adapter for Zentrol."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant

from ..helpers.errors import CommandNotSupported, DeviceUnavailable
from .base import BaseAdapter

_LOGGER = logging.getLogger(__name__)

# Samsung TV command mapping — uses HA samsungtv integration
SAMSUNG_KEY_MAP: dict[str, str] = {
    "power": "KEY_POWER",
    "power_on": "KEY_POWERON",
    "power_off": "KEY_POWEROFF",
    "volume_up": "KEY_VOLUP",
    "volume_down": "KEY_VOLDOWN",
    "mute": "KEY_MUTE",
    "home": "KEY_HOME",
    "back": "KEY_RETURN",
    "up": "KEY_UP",
    "down": "KEY_DOWN",
    "left": "KEY_LEFT",
    "right": "KEY_RIGHT",
    "select": "KEY_ENTER",
    "menu": "KEY_MENU",
    "play": "KEY_PLAY",
    "pause": "KEY_PAUSE",
    "play_pause": "KEY_PLAY",
    "stop": "KEY_STOP",
    "rewind": "KEY_REWIND",
    "fast_forward": "KEY_FF",
    "next": "KEY_FF",
    "previous": "KEY_REWIND",
    "channel_up": "KEY_CHUP",
    "channel_down": "KEY_CHDOWN",
    "settings": "KEY_MENU",
    "input_source": "KEY_SOURCE",
}

SAMSUNG_APP_MAP: dict[str, str] = {
    "netflix": "Netflix",
    "youtube": "YouTube",
    "prime_video": "Prime Video",
    "disney_plus": "Disney+",
    "spotify": "Spotify",
    "plex": "Plex",
}


class SamsungTVAdapter(BaseAdapter):
    """Adapter for Samsung TVs."""

    capabilities = {
        "power": True,
        "volume": True,
        "mute": True,
        "navigation": True,
        "media_controls": True,
        "apps": True,
        "text_input": False,
        "source_select": True,
    }

    supported_commands = set(SAMSUNG_KEY_MAP.keys()) | set(SAMSUNG_APP_MAP.keys())

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        """Initialize Samsung TV adapter."""
        super().__init__(hass, config)
        self._entity_id: str = config.get("entity_id", "")

    async def connect(self) -> bool:
        """Check entity availability."""
        state = self.hass.states.get(self._entity_id)
        if state is None:
            self._available = False
            return False
        self._available = state.state != "unavailable"
        return self._available

    async def disconnect(self) -> None:
        """No persistent connection."""
        self._available = False

    def translate(self, command: str) -> dict[str, Any]:
        """Translate to Samsung remote key."""
        command_lower = command.strip().lower()

        if command_lower in SAMSUNG_APP_MAP:
            return {"type": "app_launch", "app_name": SAMSUNG_APP_MAP[command_lower]}

        if command_lower not in SAMSUNG_KEY_MAP:
            raise CommandNotSupported(
                f"Command '{command}' not supported by Samsung TV adapter"
            )
        return {"type": "key", "key": SAMSUNG_KEY_MAP[command_lower]}

    async def execute(self, translated_command: dict[str, Any]) -> bool:
        """Execute Samsung command via HA remote service."""
        if not self._available:
            raise DeviceUnavailable("Samsung TV is not available")

        try:
            cmd_type = translated_command.get("type")

            if cmd_type == "key":
                await self.hass.services.async_call(
                    "remote",
                    "send_command",
                    {
                        "entity_id": self._entity_id,
                        "command": translated_command["key"],
                    },
                    blocking=True,
                )
            elif cmd_type == "app_launch":
                await self.hass.services.async_call(
                    "media_player",
                    "select_source",
                    {
                        "entity_id": self._entity_id,
                        "source": translated_command["app_name"],
                    },
                    blocking=True,
                )
            else:
                return False

            return True
        except Exception:
            _LOGGER.exception("Failed to execute Samsung TV command")
            return False

    async def launch_app(self, app_id: str) -> bool:
        """Launch app on Samsung TV."""
        app_name = SAMSUNG_APP_MAP.get(app_id.lower(), app_id)
        try:
            await self.hass.services.async_call(
                "media_player",
                "select_source",
                {"entity_id": self._entity_id, "source": app_name},
                blocking=True,
            )
            return True
        except Exception:
            _LOGGER.exception("Failed to launch app: %s", app_id)
            return False

    async def get_state(self) -> dict[str, Any]:
        """Get state from HA entity."""
        state = self.hass.states.get(self._entity_id)
        if state is None:
            return {"power": "off", "available": False}

        return {
            "power": "on" if state.state == "on" else "off",
            "available": state.state != "unavailable",
            "source": state.attributes.get("source", ""),
            "volume": state.attributes.get("volume_level", 0),
            "muted": state.attributes.get("is_volume_muted", False),
            "state": state.state,
        }
