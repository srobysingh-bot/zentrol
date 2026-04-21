"""Config flow for Zentrol integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult

from .const import (
    CONF_DEVICE_NAME,
    CONF_DEVICE_TYPE,
    CONF_ENTITY_ID,
    CONF_HOST,
    CONF_PORT,
    DEFAULT_NAME,
    DEFAULT_PORT,
    DEVICE_TYPE_GENERIC,
    DOMAIN,
    SUPPORTED_DEVICE_TYPES,
)

_LOGGER = logging.getLogger(__name__)


class ZentrolConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Zentrol.

    Flow: User → Select Device Type → Enter Details → Validate → Save
    """

    VERSION = 1

    def __init__(self) -> None:
        """Initialize config flow."""
        self._device_type: str = DEVICE_TYPE_GENERIC
        self._device_name: str = DEFAULT_NAME
        self._host: str = ""
        self._port: int = DEFAULT_PORT
        self._entity_id: str = ""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Step 1: Select device type."""
        errors: dict[str, str] = {}

        if user_input is not None:
            self._device_type = user_input[CONF_DEVICE_TYPE]
            return await self.async_step_details()

        schema = vol.Schema(
            {
                vol.Required(CONF_DEVICE_TYPE, default=DEVICE_TYPE_GENERIC): vol.In(
                    SUPPORTED_DEVICE_TYPES
                ),
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
            description_placeholders={"device_types": ", ".join(SUPPORTED_DEVICE_TYPES.values())},
        )

    async def async_step_details(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Step 2: Enter device details (name, host/entity)."""
        errors: dict[str, str] = {}

        if user_input is not None:
            self._device_name = user_input.get(CONF_DEVICE_NAME, DEFAULT_NAME)
            self._host = user_input.get(CONF_HOST, "")
            self._port = user_input.get(CONF_PORT, DEFAULT_PORT)
            self._entity_id = user_input.get(CONF_ENTITY_ID, "")

            # Validate
            if not self._entity_id and not self._host:
                errors["base"] = "no_host_or_entity"
            else:
                # Set unique ID to prevent duplicates
                unique_id = f"zentrol_{self._device_type}_{self._entity_id or self._host}"
                await self.async_set_unique_id(unique_id)
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=self._device_name,
                    data={
                        CONF_DEVICE_TYPE: self._device_type,
                        CONF_DEVICE_NAME: self._device_name,
                        CONF_HOST: self._host,
                        CONF_PORT: self._port,
                        CONF_ENTITY_ID: self._entity_id,
                    },
                )

        # Build schema based on device type
        schema_dict: dict[Any, Any] = {
            vol.Required(CONF_DEVICE_NAME, default=DEFAULT_NAME): str,
        }

        # All device types can use an existing entity
        schema_dict[vol.Optional(CONF_ENTITY_ID, default="")] = str

        # Network-connected devices also need host/port
        if self._device_type not in (DEVICE_TYPE_GENERIC,):
            schema_dict[vol.Optional(CONF_HOST, default="")] = str
            schema_dict[vol.Optional(CONF_PORT, default=DEFAULT_PORT)] = int

        schema = vol.Schema(schema_dict)

        return self.async_show_form(
            step_id="details",
            data_schema=schema,
            errors=errors,
            description_placeholders={
                "device_type": SUPPORTED_DEVICE_TYPES.get(self._device_type, self._device_type)
            },
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> ZentrolOptionsFlow:
        """Get the options flow handler."""
        return ZentrolOptionsFlow(config_entry)


class ZentrolOptionsFlow(config_entries.OptionsFlow):
    """Handle options flow for Zentrol — allows reconfiguring after setup."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        self._config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage the options."""
        errors: dict[str, str] = {}

        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        current = self._config_entry.data

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_DEVICE_NAME,
                    default=current.get(CONF_DEVICE_NAME, DEFAULT_NAME),
                ): str,
                vol.Optional(
                    CONF_ENTITY_ID,
                    default=current.get(CONF_ENTITY_ID, ""),
                ): str,
                vol.Optional(
                    CONF_HOST,
                    default=current.get(CONF_HOST, ""),
                ): str,
                vol.Optional(
                    CONF_PORT,
                    default=current.get(CONF_PORT, DEFAULT_PORT),
                ): int,
            }
        )

        return self.async_show_form(
            step_id="init",
            data_schema=schema,
            errors=errors,
        )
