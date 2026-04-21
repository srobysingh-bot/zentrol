"""Media player entity platform for Zentrol."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.media_player import (
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from ..const import CONF_DEVICE_NAME, CONF_DEVICE_TYPE, DOMAIN
from ..coordinator import ZentrolCoordinator
from ..helpers.capabilities import CAP_APP_LAUNCH, CAP_MEDIA_CONTROLS, CAP_VOLUME, has_capability

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Zentrol media player entity from a config entry."""
    entry_data = hass.data[DOMAIN]["entries"][entry.entry_id]
    coordinator = entry_data["coordinator"]
    config = entry_data["config"]

    async_add_entities(
        [ZentrolMediaPlayer(coordinator, entry, config)],
        update_before_add=True,
    )


class ZentrolMediaPlayer(CoordinatorEntity[ZentrolCoordinator], MediaPlayerEntity):
    """Zentrol Media Player entity — optional, provides volume/play/pause/source.

    Thin wrapper over the controller for media_player-specific features.
    """

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: ZentrolCoordinator,
        entry: ConfigEntry,
        config: dict[str, Any],
    ) -> None:
        """Initialize media player entity."""
        super().__init__(coordinator)
        self._entry = entry
        self._config = config
        self._device_type = config.get(CONF_DEVICE_TYPE, "generic")
        self._attr_unique_id = f"{DOMAIN}_{entry.entry_id}_media_player"
        self._attr_name = f"{config.get(CONF_DEVICE_NAME, 'Zentrol')} Player"

        # Set supported features based on capabilities
        features = MediaPlayerEntityFeature(0)
        features |= MediaPlayerEntityFeature.TURN_ON
        features |= MediaPlayerEntityFeature.TURN_OFF

        if has_capability(self._device_type, CAP_VOLUME):
            features |= MediaPlayerEntityFeature.VOLUME_SET
            features |= MediaPlayerEntityFeature.VOLUME_STEP
            features |= MediaPlayerEntityFeature.VOLUME_MUTE

        if has_capability(self._device_type, CAP_MEDIA_CONTROLS):
            features |= MediaPlayerEntityFeature.PLAY
            features |= MediaPlayerEntityFeature.PAUSE
            features |= MediaPlayerEntityFeature.STOP
            features |= MediaPlayerEntityFeature.NEXT_TRACK
            features |= MediaPlayerEntityFeature.PREVIOUS_TRACK

        if has_capability(self._device_type, CAP_APP_LAUNCH):
            features |= MediaPlayerEntityFeature.SELECT_SOURCE

        self._attr_supported_features = features

    @property
    def state(self) -> MediaPlayerState:
        """Return current state."""
        if self.coordinator.data:
            power = self.coordinator.data.get("power", "off")
            if power == "on":
                state_val = self.coordinator.data.get("state", "on")
                if state_val == "playing":
                    return MediaPlayerState.PLAYING
                if state_val == "paused":
                    return MediaPlayerState.PAUSED
                if state_val == "idle":
                    return MediaPlayerState.IDLE
                return MediaPlayerState.ON
            return MediaPlayerState.OFF
        return MediaPlayerState.OFF

    @property
    def volume_level(self) -> float | None:
        """Return volume level (0..1)."""
        if self.coordinator.data:
            return self.coordinator.data.get("volume")
        return None

    @property
    def is_volume_muted(self) -> bool | None:
        """Return mute state."""
        if self.coordinator.data:
            return self.coordinator.data.get("muted")
        return None

    @property
    def source(self) -> str | None:
        """Return current source/app."""
        if self.coordinator.data:
            return self.coordinator.data.get("source") or self.coordinator.data.get("app_name")
        return None

    @property
    def device_info(self) -> dict[str, Any]:
        """Return device info."""
        return {
            "identifiers": {(DOMAIN, self._entry.entry_id)},
            "name": self._config.get(CONF_DEVICE_NAME, "Zentrol Device"),
            "manufacturer": "Zentrol",
            "model": self._device_type.replace("_", " ").title(),
            "sw_version": "1.0.0",
        }

    async def async_turn_on(self) -> None:
        """Turn on."""
        controller = self.hass.data[DOMAIN]["controller"]
        await controller.send_command(self._entry.entry_id, "power_on")
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        """Turn off."""
        controller = self.hass.data[DOMAIN]["controller"]
        await controller.send_command(self._entry.entry_id, "power_off")
        await self.coordinator.async_request_refresh()

    async def async_volume_up(self) -> None:
        """Volume up."""
        controller = self.hass.data[DOMAIN]["controller"]
        await controller.send_command(self._entry.entry_id, "volume_up")

    async def async_volume_down(self) -> None:
        """Volume down."""
        controller = self.hass.data[DOMAIN]["controller"]
        await controller.send_command(self._entry.entry_id, "volume_down")

    async def async_mute_volume(self, mute: bool) -> None:
        """Mute/unmute."""
        controller = self.hass.data[DOMAIN]["controller"]
        await controller.send_command(self._entry.entry_id, "mute")

    async def async_media_play(self) -> None:
        """Play."""
        controller = self.hass.data[DOMAIN]["controller"]
        await controller.send_command(self._entry.entry_id, "play")

    async def async_media_pause(self) -> None:
        """Pause."""
        controller = self.hass.data[DOMAIN]["controller"]
        await controller.send_command(self._entry.entry_id, "pause")

    async def async_media_stop(self) -> None:
        """Stop."""
        controller = self.hass.data[DOMAIN]["controller"]
        await controller.send_command(self._entry.entry_id, "stop")

    async def async_media_next_track(self) -> None:
        """Next."""
        controller = self.hass.data[DOMAIN]["controller"]
        await controller.send_command(self._entry.entry_id, "next")

    async def async_media_previous_track(self) -> None:
        """Previous."""
        controller = self.hass.data[DOMAIN]["controller"]
        await controller.send_command(self._entry.entry_id, "previous")

    async def async_select_source(self, source: str) -> None:
        """Select source / launch app."""
        controller = self.hass.data[DOMAIN]["controller"]
        await controller.launch_app(self._entry.entry_id, source)
