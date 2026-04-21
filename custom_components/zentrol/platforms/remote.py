"""Remote entity platform for Zentrol."""

from __future__ import annotations

import logging
from typing import Any, Iterable

from homeassistant.components.remote import RemoteEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from ..const import CONF_DEVICE_NAME, CONF_DEVICE_TYPE, DOMAIN
from ..coordinator import ZentrolCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Zentrol remote entity from a config entry."""
    entry_data = hass.data[DOMAIN]["entries"][entry.entry_id]
    coordinator = entry_data["coordinator"]
    config = entry_data["config"]

    async_add_entities(
        [ZentrolRemote(coordinator, entry, config)],
        update_before_add=True,
    )


class ZentrolRemote(CoordinatorEntity[ZentrolCoordinator], RemoteEntity):
    """Zentrol Remote entity — primary entity for device control.

    Supports:
    - send_command
    - turn_on / turn_off
    - state attributes (power, app, volume)
    - automations, voice assistants, dashboard usage
    """

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: ZentrolCoordinator,
        entry: ConfigEntry,
        config: dict[str, Any],
    ) -> None:
        """Initialize remote entity."""
        super().__init__(coordinator)
        self._entry = entry
        self._config = config
        self._attr_unique_id = f"{DOMAIN}_{entry.entry_id}_remote"
        self._attr_name = config.get(CONF_DEVICE_NAME, "Zentrol Remote")
        self._device_type = config.get(CONF_DEVICE_TYPE, "generic")

    @property
    def is_on(self) -> bool:
        """Return True if device is on."""
        if self.coordinator.data:
            return self.coordinator.data.get("power") == "on"
        return False

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra state attributes including capabilities."""
        attrs: dict[str, Any] = {
            "device_type": self._device_type,
        }
        if self.coordinator.data:
            data = self.coordinator.data
            for key in ("source", "app_name", "app_id", "volume", "muted"):
                if key in data:
                    attrs[key] = data[key]
            # Expose capabilities for frontend UI adaptation
            if "capabilities" in data:
                attrs["capabilities"] = data["capabilities"]
        return attrs

    @property
    def device_info(self) -> dict[str, Any]:
        """Return device info for device registry."""
        return {
            "identifiers": {(DOMAIN, self._entry.entry_id)},
            "name": self._config.get(CONF_DEVICE_NAME, "Zentrol Device"),
            "manufacturer": "Zentrol",
            "model": self._device_type.replace("_", " ").title(),
            "sw_version": "1.0.0",
        }

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on the device."""
        controller = self.hass.data[DOMAIN]["controller"]
        await controller.send_command(self._entry.entry_id, "power_on")
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off the device."""
        controller = self.hass.data[DOMAIN]["controller"]
        await controller.send_command(self._entry.entry_id, "power_off")
        await self.coordinator.async_request_refresh()

    async def async_send_command(self, command: Iterable[str], **kwargs: Any) -> None:
        """Send commands to the device."""
        controller = self.hass.data[DOMAIN]["controller"]
        for cmd in command:
            await controller.send_command(self._entry.entry_id, cmd)
