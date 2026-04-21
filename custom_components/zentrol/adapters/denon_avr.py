"""Denon AVR adapter for Zentrol."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant

from ..helpers.errors import CommandNotSupported, DeviceUnavailable
from .base import BaseAdapter

_LOGGER = logging.getLogger(__name__)

# Denon AVR command mapping — uses HA denonavr media_player services
DENON_COMMAND_MAP: dict[str, dict[str, Any]] = {
    "power": {"service": "media_player", "action": "toggle"},
    "power_on": {"service": "media_player", "action": "turn_on"},
    "power_off": {"service": "media_player", "action": "turn_off"},
    "volume_up": {"service": "media_player", "action": "volume_up"},
    "volume_down": {"service": "media_player", "action": "volume_down"},
    "mute": {"service": "media_player", "action": "volume_mute", "data": {"is_volume_muted": True}},
    "play": {"service": "media_player", "action": "media_play"},
    "pause": {"service": "media_player", "action": "media_pause"},
    "play_pause": {"service": "media_player", "action": "media_play_pause"},
    "stop": {"service": "media_player", "action": "media_stop"},
    "next": {"service": "media_player", "action": "media_next_track"},
    "previous": {"service": "media_player", "action": "media_previous_track"},
    "input_source": {"service": "media_player", "action": "select_source"},
}

# Common Denon input sources
DENON_SOURCES: list[str] = [
    "TV Audio",
    "HDMI",
    "Bluetooth",
    "Wi-Fi",
    "Tuner",
    "CD",
    "Phono",
    "AUX1",
    "AUX2",
    "Media Player",
    "Online Music",
]


class DenonAVRAdapter(BaseAdapter):
    """Adapter for Denon AVR receivers."""

    capabilities = {
        "power": True,
        "volume": True,
        "mute": True,
        "navigation": False,
        "media_controls": True,
        "apps": False,
        "text_input": False,
        "source_select": True,
    }

    supported_commands = set(DENON_COMMAND_MAP.keys())

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        """Initialize Denon AVR adapter."""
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
        """Translate to Denon AVR service call."""
        command_lower = command.strip().lower()

        if command_lower not in DENON_COMMAND_MAP:
            raise CommandNotSupported(
                f"Command '{command}' not supported by Denon AVR adapter"
            )
        return {**DENON_COMMAND_MAP[command_lower]}

    async def execute(self, translated_command: dict[str, Any]) -> bool:
        """Execute via HA media_player service."""
        if not self._available:
            raise DeviceUnavailable("Denon AVR is not available")

        try:
            service = translated_command["service"]
            action = translated_command["action"]
            data = {"entity_id": self._entity_id}
            data.update(translated_command.get("data", {}))

            await self.hass.services.async_call(
                service, action, data, blocking=True
            )
            return True
        except Exception:
            _LOGGER.exception("Failed to execute Denon AVR command")
            return False

    async def launch_app(self, app_id: str) -> bool:
        """AVRs don't have apps — select input source instead."""
        try:
            await self.hass.services.async_call(
                "media_player",
                "select_source",
                {"entity_id": self._entity_id, "source": app_id},
                blocking=True,
            )
            return True
        except Exception:
            _LOGGER.exception("Failed to select source: %s", app_id)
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
            "source_list": state.attributes.get("source_list", []),
            "state": state.state,
        }
