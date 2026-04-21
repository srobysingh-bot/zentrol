"""Device Manager for Zentrol — creates and manages adapter instances."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant

from ..adapters.android_tv import AndroidTVAdapter
from ..adapters.base import BaseAdapter
from ..adapters.denon_avr import DenonAVRAdapter
from ..adapters.firetv import FireTVAdapter
from ..adapters.generic import GenericAdapter
from ..adapters.lg_webos import LGWebOSAdapter
from ..adapters.samsung_tv import SamsungTVAdapter
from ..const import (
    DEVICE_TYPE_ANDROID_TV,
    DEVICE_TYPE_DENON_AVR,
    DEVICE_TYPE_FIRETV,
    DEVICE_TYPE_GENERIC,
    DEVICE_TYPE_LG_WEBOS,
    DEVICE_TYPE_SAMSUNG_TV,
)
from ..helpers.errors import AdapterNotFound

_LOGGER = logging.getLogger(__name__)

ADAPTER_MAP: dict[str, type[BaseAdapter]] = {
    DEVICE_TYPE_FIRETV: FireTVAdapter,
    DEVICE_TYPE_ANDROID_TV: AndroidTVAdapter,
    DEVICE_TYPE_LG_WEBOS: LGWebOSAdapter,
    DEVICE_TYPE_SAMSUNG_TV: SamsungTVAdapter,
    DEVICE_TYPE_DENON_AVR: DenonAVRAdapter,
    DEVICE_TYPE_GENERIC: GenericAdapter,
}


class DeviceManager:
    """Manages adapter instances per config entry."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize device manager."""
        self.hass = hass
        self._adapters: dict[str, BaseAdapter] = {}

    async def add_device(self, entry_id: str, config: dict[str, Any]) -> BaseAdapter:
        """Create and register an adapter for a config entry."""
        device_type = config.get("device_type", DEVICE_TYPE_GENERIC)

        adapter_class = ADAPTER_MAP.get(device_type)
        if adapter_class is None:
            raise AdapterNotFound(f"No adapter for device type: {device_type}")

        adapter = adapter_class(self.hass, config)
        await adapter.connect()

        self._adapters[entry_id] = adapter
        _LOGGER.info(
            "Registered %s adapter for entry %s",
            device_type,
            entry_id,
        )
        return adapter

    async def remove_device(self, entry_id: str) -> None:
        """Remove and disconnect an adapter."""
        adapter = self._adapters.pop(entry_id, None)
        if adapter:
            await adapter.disconnect()
            _LOGGER.info("Removed adapter for entry %s", entry_id)

    def get_adapter(self, entry_id: str) -> BaseAdapter | None:
        """Get an adapter by entry ID."""
        return self._adapters.get(entry_id)

    def get_all_adapters(self) -> dict[str, BaseAdapter]:
        """Return all registered adapters."""
        return dict(self._adapters)

    async def shutdown(self) -> None:
        """Disconnect all adapters."""
        for entry_id in list(self._adapters):
            await self.remove_device(entry_id)
