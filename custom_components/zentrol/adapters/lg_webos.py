"""LG webOS TV adapter for Zentrol."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant

from ..helpers.errors import CommandNotSupported, DeviceUnavailable
from .base import BaseAdapter

_LOGGER = logging.getLogger(__name__)

# LG webOS command mapping — uses HA webostv integration services
WEBOS_COMMAND_MAP: dict[str, dict[str, Any]] = {
    "power": {"service": "media_player", "action": "toggle"},
    "power_on": {"service": "media_player", "action": "turn_on"},
    "power_off": {"service": "media_player", "action": "turn_off"},
    "volume_up": {"service": "media_player", "action": "volume_up"},
    "volume_down": {"service": "media_player", "action": "volume_down"},
    "mute": {"service": "media_player", "action": "volume_mute", "data": {"is_volume_muted": True}},
    "home": {"service": "webostv", "action": "button", "data": {"button": "HOME"}},
    "back": {"service": "webostv", "action": "button", "data": {"button": "BACK"}},
    "up": {"service": "webostv", "action": "button", "data": {"button": "UP"}},
    "down": {"service": "webostv", "action": "button", "data": {"button": "DOWN"}},
    "left": {"service": "webostv", "action": "button", "data": {"button": "LEFT"}},
    "right": {"service": "webostv", "action": "button", "data": {"button": "RIGHT"}},
    "select": {"service": "webostv", "action": "button", "data": {"button": "ENTER"}},
    "menu": {"service": "webostv", "action": "button", "data": {"button": "MENU"}},
    "play": {"service": "media_player", "action": "media_play"},
    "pause": {"service": "media_player", "action": "media_pause"},
    "play_pause": {"service": "webostv", "action": "button", "data": {"button": "PLAY"}},
    "stop": {"service": "media_player", "action": "media_stop"},
    "rewind": {"service": "webostv", "action": "button", "data": {"button": "REWIND"}},
    "fast_forward": {"service": "webostv", "action": "button", "data": {"button": "FASTFORWARD"}},
    "channel_up": {"service": "webostv", "action": "button", "data": {"button": "CHANNELUP"}},
    "channel_down": {"service": "webostv", "action": "button", "data": {"button": "CHANNELDOWN"}},
    "settings": {"service": "webostv", "action": "button", "data": {"button": "MENU"}},
}

WEBOS_APP_MAP: dict[str, str] = {
    "netflix": "netflix",
    "youtube": "youtube.leanback.v4",
    "prime_video": "amazon",
    "disney_plus": "com.disney.disneyplus-prod",
    "spotify": "spotify-beehive",
    "plex": "cdp-30",
    "kodi": "kodi",
}


class LGWebOSAdapter(BaseAdapter):
    """Adapter for LG webOS TVs."""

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

    supported_commands = set(WEBOS_COMMAND_MAP.keys()) | set(WEBOS_APP_MAP.keys())

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        """Initialize LG webOS adapter."""
        super().__init__(hass, config)
        self._entity_id: str = config.get("entity_id", "")

    async def connect(self) -> bool:
        """Check if the webOS entity is available."""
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
        """Translate to webOS service call."""
        command_lower = command.strip().lower()

        if command_lower in WEBOS_APP_MAP:
            return {"type": "app_launch", "app_id": WEBOS_APP_MAP[command_lower]}

        if command_lower not in WEBOS_COMMAND_MAP:
            raise CommandNotSupported(
                f"Command '{command}' not supported by LG webOS adapter"
            )
        return {"type": "command", **WEBOS_COMMAND_MAP[command_lower]}

    async def execute(self, translated_command: dict[str, Any]) -> bool:
        """Execute the translated command."""
        if not self._available:
            raise DeviceUnavailable("LG TV is not available")

        try:
            cmd_type = translated_command.get("type")

            if cmd_type == "app_launch":
                await self.hass.services.async_call(
                    "webostv",
                    "select_source",
                    {
                        "entity_id": self._entity_id,
                        "source": translated_command["app_id"],
                    },
                    blocking=True,
                )
            elif cmd_type == "command":
                service = translated_command["service"]
                action = translated_command["action"]
                data = {"entity_id": self._entity_id}
                data.update(translated_command.get("data", {}))

                await self.hass.services.async_call(
                    service, action, data, blocking=True
                )
            else:
                return False

            return True
        except Exception:
            _LOGGER.exception("Failed to execute webOS command")
            return False

    async def launch_app(self, app_id: str) -> bool:
        """Launch app on LG TV."""
        known_id = WEBOS_APP_MAP.get(app_id.lower(), app_id)
        try:
            await self.hass.services.async_call(
                "webostv",
                "select_source",
                {"entity_id": self._entity_id, "source": known_id},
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
