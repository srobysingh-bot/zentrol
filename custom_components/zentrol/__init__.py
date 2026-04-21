"""The Zentrol integration — Universal Remote System for Home Assistant.

Production-grade integration with:
- Auto frontend card registration (no manual resource add)
- Service registration (send_command, launch_app, custom_action)
- DataUpdateCoordinator for state sync
- Config migration support
- Structured logging
"""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv, entity_registry as er

from .const import (
    ATTR_ACTION,
    ATTR_ACTION_DATA,
    ATTR_APP_ID,
    ATTR_COMMAND,
    ATTR_ENTITY_ID,
    DOMAIN,
    PLATFORMS,
    SERVICE_CUSTOM_ACTION,
    SERVICE_LAUNCH_APP,
    SERVICE_SEND_COMMAND,
    VERSION,
)
from .coordinator import ZentrolCoordinator
from .core.controller import ZentrolController
from .core.device_manager import DeviceManager

_LOGGER = logging.getLogger(__name__)

# Frontend card URL (served by HA from www/)
CARD_URL = "/local/zentrol-card/zentrol-card.js"

# Config entry schema version for migration
CONFIG_VERSION = 1

# Service schemas
SEND_COMMAND_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_ENTITY_ID): cv.entity_id,
        vol.Required(ATTR_COMMAND): cv.string,
    }
)

LAUNCH_APP_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_ENTITY_ID): cv.entity_id,
        vol.Required(ATTR_APP_ID): cv.string,
    }
)

CUSTOM_ACTION_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_ENTITY_ID): cv.entity_id,
        vol.Required(ATTR_ACTION): cv.string,
        vol.Optional(ATTR_ACTION_DATA): dict,
    }
)


async def async_setup(hass: HomeAssistant, config: dict[str, Any]) -> bool:
    """Set up the Zentrol integration.

    - Registers the frontend card automatically (no manual resource add)
    - YAML config is not used (config flow only)
    """
    hass.data.setdefault(DOMAIN, {})

    # AUTO-REGISTER FRONTEND CARD — user never needs to add resource manually
    add_extra_js_url(hass, CARD_URL)
    _LOGGER.info("Zentrol frontend card registered at %s", CARD_URL)

    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Zentrol from a config entry."""
    hass.data.setdefault(DOMAIN, {})

    _LOGGER.debug("Setting up Zentrol entry: %s (%s)", entry.title, entry.entry_id)

    # Initialize device manager and controller (shared across entries)
    if "device_manager" not in hass.data[DOMAIN]:
        device_manager = DeviceManager(hass)
        controller = ZentrolController(hass, device_manager)
        hass.data[DOMAIN]["device_manager"] = device_manager
        hass.data[DOMAIN]["controller"] = controller

        # Register services once
        await _async_register_services(hass)
        _LOGGER.info("Zentrol controller and services initialized")
    else:
        device_manager = hass.data[DOMAIN]["device_manager"]
        controller = hass.data[DOMAIN]["controller"]

    # Create adapter for this entry
    try:
        await device_manager.add_device(entry.entry_id, dict(entry.data))
        _LOGGER.info(
            "Zentrol adapter created for %s (type: %s)",
            entry.title,
            entry.data.get("device_type", "unknown"),
        )
    except Exception:
        _LOGGER.exception("Failed to create adapter for %s", entry.title)
        return False

    # Create coordinator for this entry
    coordinator = ZentrolCoordinator(hass, entry.entry_id)
    try:
        await coordinator.async_config_entry_first_refresh()
    except Exception:
        _LOGGER.warning(
            "Initial state refresh failed for %s — will retry on next interval",
            entry.title,
        )

    # Store coordinator per entry
    hass.data[DOMAIN].setdefault("coordinators", {})
    hass.data[DOMAIN]["coordinators"][entry.entry_id] = coordinator

    # Store entry data for entity platforms to access
    hass.data[DOMAIN].setdefault("entries", {})
    hass.data[DOMAIN]["entries"][entry.entry_id] = {
        "config": dict(entry.data),
        "coordinator": coordinator,
    }

    # Forward setup to entity platforms
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Listen for options updates
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    _LOGGER.info("Zentrol setup complete for %s (v%s)", entry.title, VERSION)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a Zentrol config entry."""
    _LOGGER.debug("Unloading Zentrol entry: %s", entry.title)

    # Unload platforms
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    if unload_ok:
        # Remove adapter
        device_manager: DeviceManager = hass.data[DOMAIN]["device_manager"]
        await device_manager.remove_device(entry.entry_id)

        # Remove coordinator
        hass.data[DOMAIN].get("coordinators", {}).pop(entry.entry_id, None)
        hass.data[DOMAIN].get("entries", {}).pop(entry.entry_id, None)

        # If no entries remain, clean up
        if not hass.data[DOMAIN].get("entries"):
            await device_manager.shutdown()
            hass.data.pop(DOMAIN, None)
            _LOGGER.info("All Zentrol entries unloaded, cleaned up")

    return unload_ok


async def async_migrate_entry(hass: HomeAssistant, config_entry: ConfigEntry) -> bool:
    """Migrate config entry to current version.

    Supports future config schema changes without breaking existing installs.
    """
    _LOGGER.debug(
        "Migrating Zentrol config entry from version %s to %s",
        config_entry.version,
        CONFIG_VERSION,
    )

    if config_entry.version == CONFIG_VERSION:
        return True

    if config_entry.version > CONFIG_VERSION:
        _LOGGER.error(
            "Cannot migrate Zentrol config entry version %s — downgrading is not supported",
            config_entry.version,
        )
        return False

    # Future migration logic goes here
    # Example:
    # if config_entry.version == 1:
    #     new_data = {**config_entry.data, "new_field": "default_value"}
    #     hass.config_entries.async_update_entry(config_entry, data=new_data, version=2)

    _LOGGER.info("Zentrol config entry migration complete")
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle options update — reload the entry."""
    _LOGGER.debug("Zentrol options updated for %s, reloading", entry.title)
    await hass.config_entries.async_reload(entry.entry_id)


async def _async_register_services(hass: HomeAssistant) -> None:
    """Register Zentrol services."""

    def _find_entry_id(entity_id: str) -> str | None:
        """Find the config entry ID for a given entity ID."""
        ent_reg = er.async_get(hass)
        entity_entry = ent_reg.async_get(entity_id)
        if entity_entry and entity_entry.config_entry_id:
            return entity_entry.config_entry_id

        # Fallback: search through stored entries
        for entry_id, entry_data in hass.data.get(DOMAIN, {}).get("entries", {}).items():
            config = entry_data.get("config", {})
            if config.get("entity_id") == entity_id:
                return entry_id

        return None

    async def handle_send_command(call: ServiceCall) -> None:
        """Handle the send_command service call."""
        entity_id = call.data[ATTR_ENTITY_ID]
        command = call.data[ATTR_COMMAND]

        _LOGGER.debug("Service send_command: entity=%s command=%s", entity_id, command)

        entry_id = _find_entry_id(entity_id)
        if entry_id is None:
            _LOGGER.error("No Zentrol entry found for entity: %s", entity_id)
            return

        controller: ZentrolController = hass.data[DOMAIN]["controller"]
        try:
            await controller.send_command(entry_id, command)
        except Exception:
            _LOGGER.exception(
                "Failed to execute send_command: entity=%s command=%s",
                entity_id,
                command,
            )

    async def handle_launch_app(call: ServiceCall) -> None:
        """Handle the launch_app service call."""
        entity_id = call.data[ATTR_ENTITY_ID]
        app_id = call.data[ATTR_APP_ID]

        _LOGGER.debug("Service launch_app: entity=%s app=%s", entity_id, app_id)

        entry_id = _find_entry_id(entity_id)
        if entry_id is None:
            _LOGGER.error("No Zentrol entry found for entity: %s", entity_id)
            return

        controller: ZentrolController = hass.data[DOMAIN]["controller"]
        try:
            await controller.launch_app(entry_id, app_id)
        except Exception:
            _LOGGER.exception(
                "Failed to execute launch_app: entity=%s app=%s",
                entity_id,
                app_id,
            )

    async def handle_custom_action(call: ServiceCall) -> None:
        """Handle the custom_action service call."""
        entity_id = call.data[ATTR_ENTITY_ID]
        action = call.data[ATTR_ACTION]
        action_data = call.data.get(ATTR_ACTION_DATA)

        _LOGGER.debug(
            "Service custom_action: entity=%s action=%s data=%s",
            entity_id,
            action,
            action_data,
        )

        entry_id = _find_entry_id(entity_id)
        if entry_id is None:
            _LOGGER.error("No Zentrol entry found for entity: %s", entity_id)
            return

        controller: ZentrolController = hass.data[DOMAIN]["controller"]
        try:
            await controller.custom_action(entry_id, action, action_data)
        except Exception:
            _LOGGER.exception(
                "Failed to execute custom_action: entity=%s action=%s",
                entity_id,
                action,
            )

    hass.services.async_register(
        DOMAIN, SERVICE_SEND_COMMAND, handle_send_command, schema=SEND_COMMAND_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_LAUNCH_APP, handle_launch_app, schema=LAUNCH_APP_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_CUSTOM_ACTION, handle_custom_action, schema=CUSTOM_ACTION_SCHEMA
    )

    _LOGGER.info("Zentrol services registered: send_command, launch_app, custom_action")
