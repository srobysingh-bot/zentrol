"""Data coordinator for Zentrol."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DOMAIN, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)


class ZentrolCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator to poll device state at regular intervals."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry_id: str,
    ) -> None:
        """Initialize coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{entry_id}",
            update_interval=timedelta(seconds=SCAN_INTERVAL),
        )
        self.entry_id = entry_id

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch state from the controller."""
        controller = self.hass.data.get(DOMAIN, {}).get("controller")
        if controller is None:
            raise UpdateFailed("Zentrol controller not initialized")

        try:
            return await controller.get_device_state(self.entry_id)
        except Exception as err:
            raise UpdateFailed(f"Failed to update device state: {err}") from err
