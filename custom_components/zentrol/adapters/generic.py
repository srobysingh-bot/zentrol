"""Generic remote adapter for Zentrol — works with any HA remote/media_player entity."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant

from ..helpers.errors import DeviceUnavailable
from .base import BaseAdapter

_LOGGER = logging.getLogger(__name__)


class GenericAdapter(BaseAdapter):
    """Generic adapter that delegates to HA remote.send_command or media_player services.

    Works with any device already configured in HA that exposes
    a remote or media_player entity.
    """

    capabilities = {
        "power": True,
        "volume": True,
        "mute": True,
        "navigation": True,
        "media_controls": True,
        "apps": False,
        "text_input": False,
        "source_select": False,
    }

    # Generic adapter accepts all commands (pass-through)
    def supports(self, command: str) -> bool:
        """Generic adapter supports any command — it's a pass-through."""
        return True

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        """Initialize generic adapter."""
        super().__init__(hass, config)
        self._entity_id: str = config.get("entity_id", "")
        self._domain: str = self._entity_id.split(".")[0] if self._entity_id else "remote"

    async def connect(self) -> bool:
        """Verify the underlying entity exists and is available."""
        state = self.hass.states.get(self._entity_id)
        if state is None:
            _LOGGER.error("Entity %s not found", self._entity_id)
            self._available = False
            return False
        self._available = state.state != "unavailable"
        return self._available

    async def disconnect(self) -> None:
        """No persistent connection."""
        self._available = False

    def translate(self, command: str) -> str:
        """Pass through — generic adapter sends commands as-is."""
        return command.strip().lower()

    async def execute(self, translated_command: str) -> bool:
        """Execute via HA remote.send_command or media_player service."""
        if not self._available:
            raise DeviceUnavailable("Device is not available")

        try:
            if self._domain == "remote":
                await self.hass.services.async_call(
                    "remote",
                    "send_command",
                    {
                        "entity_id": self._entity_id,
                        "command": translated_command,
                    },
                    blocking=True,
                )
            elif self._domain == "media_player":
                # Map common commands to media_player service actions
                action_map = {
                    "power_on": "turn_on",
                    "power_off": "turn_off",
                    "power": "toggle",
                    "volume_up": "volume_up",
                    "volume_down": "volume_down",
                    "mute": "volume_mute",
                    "play": "media_play",
                    "pause": "media_pause",
                    "play_pause": "media_play_pause",
                    "stop": "media_stop",
                    "next": "media_next_track",
                    "previous": "media_previous_track",
                }

                action = action_map.get(translated_command)
                if action:
                    data: dict[str, Any] = {"entity_id": self._entity_id}
                    if action == "volume_mute":
                        data["is_volume_muted"] = True
                    await self.hass.services.async_call(
                        "media_player", action, data, blocking=True
                    )
                else:
                    _LOGGER.warning(
                        "No media_player mapping for command: %s",
                        translated_command,
                    )
                    return False
            else:
                _LOGGER.error("Unsupported entity domain: %s", self._domain)
                return False

            return True

        except Exception:
            _LOGGER.exception("Failed to execute generic command: %s", translated_command)
            return False

    async def launch_app(self, app_id: str) -> bool:
        """Attempt to launch app via select_source or send_command."""
        try:
            if self._domain == "media_player":
                await self.hass.services.async_call(
                    "media_player",
                    "select_source",
                    {"entity_id": self._entity_id, "source": app_id},
                    blocking=True,
                )
            elif self._domain == "remote":
                await self.hass.services.async_call(
                    "remote",
                    "send_command",
                    {"entity_id": self._entity_id, "command": app_id},
                    blocking=True,
                )
            else:
                return False
            return True
        except Exception:
            _LOGGER.exception("Failed to launch app: %s", app_id)
            return False

    async def get_state(self) -> dict[str, Any]:
        """Get current state from HA entity."""
        state = self.hass.states.get(self._entity_id)
        if state is None:
            return {"power": "off", "available": False}

        result: dict[str, Any] = {
            "power": "on" if state.state not in ("off", "standby", "unavailable") else "off",
            "available": state.state != "unavailable",
            "state": state.state,
        }

        # Add any available attributes
        for attr in ("source", "volume_level", "is_volume_muted", "app_name", "app_id"):
            if attr in state.attributes:
                result[attr] = state.attributes[attr]

        return result
