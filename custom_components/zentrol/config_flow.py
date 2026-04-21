"""Config flow for Zentrol integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components.media_player import MediaPlayerEntityFeature
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .const import (
    CONF_CAPABILITIES,
    CONF_DEVICE_NAME,
    CONF_DEVICE_TYPE,
    CONF_ENTITY_ID,
    CONF_HOST,
    CONF_PORT,
    CONF_SETUP_MODE,
    DEFAULT_NAME,
    DEFAULT_PORT,
    DEVICE_TYPE_ANDROID_TV,
    DEVICE_TYPE_DENON_AVR,
    DEVICE_TYPE_FIRETV,
    DEVICE_TYPE_GENERIC,
    DEVICE_TYPE_LG_WEBOS,
    DEVICE_TYPE_SAMSUNG_TV,
    DOMAIN,
    SETUP_MODE_EXISTING,
    SETUP_MODE_MANUAL,
    SUPPORTED_DEVICE_TYPES,
)

_LOGGER = logging.getLogger(__name__)

# HA integration platform → Zentrol device type
_PLATFORM_TO_DEVICE_TYPE: dict[str, str] = {
    "androidtv": DEVICE_TYPE_ANDROID_TV,  # refined further by name heuristics
    "firetv": DEVICE_TYPE_FIRETV,
    "webostv": DEVICE_TYPE_LG_WEBOS,
    "samsungtv": DEVICE_TYPE_SAMSUNG_TV,
    "denonavr": DEVICE_TYPE_DENON_AVR,
}

_FIRETV_HINTS = ("fire_tv", "firetv", "fire tv", "amazon fire", "firestick", "fire stick")


def _infer_device_type(entity_id: str, platform: str | None, friendly_name: str) -> str:
    """Infer Zentrol device type from entity platform, id, and name."""
    eid_lower = entity_id.lower()
    name_lower = friendly_name.lower()

    if platform and platform in _PLATFORM_TO_DEVICE_TYPE:
        device_type = _PLATFORM_TO_DEVICE_TYPE[platform]
        # androidtv platform covers both Fire TV and Android TV — refine with name
        if device_type == DEVICE_TYPE_ANDROID_TV:
            if any(h in eid_lower or h in name_lower for h in _FIRETV_HINTS):
                return DEVICE_TYPE_FIRETV
        return device_type

    # Name/entity_id heuristics when platform is unmapped
    if any(h in eid_lower or h in name_lower for h in _FIRETV_HINTS):
        return DEVICE_TYPE_FIRETV
    if "android" in eid_lower or "android" in name_lower:
        return DEVICE_TYPE_ANDROID_TV
    if "lg" in name_lower or "webos" in name_lower:
        return DEVICE_TYPE_LG_WEBOS
    if "samsung" in eid_lower or "samsung" in name_lower:
        return DEVICE_TYPE_SAMSUNG_TV
    if "denon" in name_lower or "avr" in name_lower or "receiver" in name_lower:
        return DEVICE_TYPE_DENON_AVR

    return DEVICE_TYPE_GENERIC


def _detect_capabilities(supported_features: int, source_list: list | None) -> dict[str, bool]:
    """Detect device capabilities from media_player supported_features bitmask."""
    has_volume = bool(
        supported_features
        & (MediaPlayerEntityFeature.VOLUME_SET | MediaPlayerEntityFeature.VOLUME_STEP)
    )
    has_mute = bool(supported_features & MediaPlayerEntityFeature.VOLUME_MUTE)
    has_media = bool(
        supported_features & (MediaPlayerEntityFeature.PLAY | MediaPlayerEntityFeature.PAUSE)
    )
    has_source = bool(supported_features & MediaPlayerEntityFeature.SELECT_SOURCE)
    has_apps = has_source and bool(source_list)

    return {
        "power": True,
        "volume": has_volume,
        "mute": has_mute,
        "navigation": True,  # can't detect from supported_features; default on
        "media_controls": has_media,
        "apps": has_apps,
        "text_input": False,
        "source_select": has_source,
    }


class ZentrolConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Zentrol.

    Step 1 (user):   Choose setup mode — existing HA device or manual.
    Step 2a (pick_entity): Select entity from dropdown; auto-detects device type + capabilities.
    Step 2b (manual): Enter device type + host/port manually.
    """

    VERSION = 1

    def __init__(self) -> None:
        """Initialize config flow."""
        self._setup_mode: str = SETUP_MODE_EXISTING
        self._device_type: str = DEVICE_TYPE_GENERIC
        self._device_name: str = DEFAULT_NAME
        self._entity_id: str = ""
        self._host: str = ""
        self._port: int = DEFAULT_PORT
        self._capabilities: dict[str, bool] = {}

    # ------------------------------------------------------------------
    # Step 1: Choose setup mode
    # ------------------------------------------------------------------

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Step 1: Select setup mode."""
        if user_input is not None:
            self._setup_mode = user_input[CONF_SETUP_MODE]
            if self._setup_mode == SETUP_MODE_EXISTING:
                return await self.async_step_pick_entity()
            return await self.async_step_manual()

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SETUP_MODE, default=SETUP_MODE_EXISTING): SelectSelector(
                        SelectSelectorConfig(
                            options=[
                                {"value": SETUP_MODE_EXISTING, "label": "Use existing HA device (recommended)"},
                                {"value": SETUP_MODE_MANUAL, "label": "Add device manually (IP/host)"},
                            ],
                            mode=SelectSelectorMode.LIST,
                        )
                    ),
                }
            ),
        )

    # ------------------------------------------------------------------
    # Step 2a: Pick existing entity
    # ------------------------------------------------------------------

    async def async_step_pick_entity(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Step 2a: Select an existing HA media_player or remote entity."""
        errors: dict[str, str] = {}

        if user_input is not None:
            entity_id: str = user_input[CONF_ENTITY_ID]
            state = self.hass.states.get(entity_id)

            if state is None:
                errors[CONF_ENTITY_ID] = "entity_not_found"
            else:
                # Resolve platform from entity registry
                ent_reg = er.async_get(self.hass)
                entity_entry = ent_reg.async_get(entity_id)
                platform = entity_entry.platform if entity_entry else None

                friendly_name: str = (
                    state.attributes.get("friendly_name") or entity_id
                )
                device_name: str = user_input.get(CONF_DEVICE_NAME, "").strip() or friendly_name

                # Auto-detect device type
                self._device_type = _infer_device_type(entity_id, platform, friendly_name)

                # Auto-detect capabilities from supported_features
                supported_features: int = state.attributes.get("supported_features", 0)
                source_list: list | None = state.attributes.get("source_list")
                self._capabilities = _detect_capabilities(supported_features, source_list)

                _LOGGER.info(
                    "Auto-detected device type '%s' for entity '%s' (platform: %s)",
                    self._device_type,
                    entity_id,
                    platform,
                )

                # Prevent duplicate entries
                unique_id = f"zentrol_{entity_id}"
                await self.async_set_unique_id(unique_id)
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=device_name,
                    data={
                        CONF_DEVICE_TYPE: self._device_type,
                        CONF_DEVICE_NAME: device_name,
                        CONF_ENTITY_ID: entity_id,
                        CONF_HOST: "",
                        CONF_PORT: DEFAULT_PORT,
                        CONF_SETUP_MODE: SETUP_MODE_EXISTING,
                        CONF_CAPABILITIES: self._capabilities,
                    },
                )

        return self.async_show_form(
            step_id="pick_entity",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_ENTITY_ID): EntitySelector(
                        EntitySelectorConfig(domain=["media_player", "remote"])
                    ),
                    vol.Optional(CONF_DEVICE_NAME, default=""): TextSelector(
                        TextSelectorConfig(type=TextSelectorType.TEXT)
                    ),
                }
            ),
            errors=errors,
        )

    # ------------------------------------------------------------------
    # Step 2b: Manual entry
    # ------------------------------------------------------------------

    async def async_step_manual(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Step 2b: Manually configure device type and network details."""
        errors: dict[str, str] = {}

        if user_input is not None:
            device_name: str = user_input.get(CONF_DEVICE_NAME, "").strip() or DEFAULT_NAME
            host: str = user_input.get(CONF_HOST, "").strip()
            port: int = user_input.get(CONF_PORT, DEFAULT_PORT)
            device_type: str = user_input[CONF_DEVICE_TYPE]

            if not host:
                errors[CONF_HOST] = "host_required"
            else:
                unique_id = f"zentrol_{device_type}_{host}_{port}"
                await self.async_set_unique_id(unique_id)
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=device_name,
                    data={
                        CONF_DEVICE_TYPE: device_type,
                        CONF_DEVICE_NAME: device_name,
                        CONF_ENTITY_ID: "",
                        CONF_HOST: host,
                        CONF_PORT: port,
                        CONF_SETUP_MODE: SETUP_MODE_MANUAL,
                        CONF_CAPABILITIES: {},
                    },
                )

        return self.async_show_form(
            step_id="manual",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_DEVICE_TYPE, default=DEVICE_TYPE_GENERIC): SelectSelector(
                        SelectSelectorConfig(
                            options=[
                                {"value": k, "label": v}
                                for k, v in SUPPORTED_DEVICE_TYPES.items()
                            ],
                            mode=SelectSelectorMode.LIST,
                        )
                    ),
                    vol.Optional(CONF_DEVICE_NAME, default=""): TextSelector(
                        TextSelectorConfig(type=TextSelectorType.TEXT)
                    ),
                    vol.Required(CONF_HOST): TextSelector(
                        TextSelectorConfig(type=TextSelectorType.TEXT)
                    ),
                    vol.Optional(CONF_PORT, default=DEFAULT_PORT): NumberSelector(
                        NumberSelectorConfig(
                            min=1,
                            max=65535,
                            step=1,
                            mode=NumberSelectorMode.BOX,
                        )
                    ),
                }
            ),
            errors=errors,
        )

    # ------------------------------------------------------------------
    # Options flow
    # ------------------------------------------------------------------

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> ZentrolOptionsFlow:
        """Return the options flow handler."""
        return ZentrolOptionsFlow(config_entry)


class ZentrolOptionsFlow(config_entries.OptionsFlow):
    """Handle options flow for Zentrol — allows reconfiguring after setup."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        self._config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Show reconfiguration form."""
        errors: dict[str, str] = {}
        current = self._config_entry.data
        setup_mode = current.get(CONF_SETUP_MODE, SETUP_MODE_EXISTING)

        if user_input is not None:
            # Re-validate entity exists if one is provided
            entity_id = user_input.get(CONF_ENTITY_ID, "")
            if entity_id and self.hass.states.get(entity_id) is None:
                errors[CONF_ENTITY_ID] = "entity_not_found"
            else:
                device_name = user_input.get(CONF_DEVICE_NAME, "").strip()
                if not device_name:
                    if entity_id:
                        state = self.hass.states.get(entity_id)
                        device_name = (
                            state.attributes.get("friendly_name") if state else entity_id
                        ) or entity_id
                    else:
                        device_name = current.get(CONF_DEVICE_NAME, DEFAULT_NAME)

                return self.async_create_entry(
                    title=device_name,
                    data={**current, **user_input, CONF_DEVICE_NAME: device_name},
                )

        if setup_mode == SETUP_MODE_EXISTING:
            schema = vol.Schema(
                {
                    vol.Required(
                        CONF_ENTITY_ID,
                        default=current.get(CONF_ENTITY_ID, ""),
                    ): EntitySelector(
                        EntitySelectorConfig(domain=["media_player", "remote"])
                    ),
                    vol.Optional(
                        CONF_DEVICE_NAME,
                        default=current.get(CONF_DEVICE_NAME, ""),
                    ): TextSelector(TextSelectorConfig(type=TextSelectorType.TEXT)),
                }
            )
        else:
            schema = vol.Schema(
                {
                    vol.Optional(
                        CONF_DEVICE_NAME,
                        default=current.get(CONF_DEVICE_NAME, DEFAULT_NAME),
                    ): TextSelector(TextSelectorConfig(type=TextSelectorType.TEXT)),
                    vol.Optional(
                        CONF_HOST,
                        default=current.get(CONF_HOST, ""),
                    ): TextSelector(TextSelectorConfig(type=TextSelectorType.TEXT)),
                    vol.Optional(
                        CONF_PORT,
                        default=current.get(CONF_PORT, DEFAULT_PORT),
                    ): NumberSelector(
                        NumberSelectorConfig(
                            min=1, max=65535, step=1, mode=NumberSelectorMode.BOX
                        )
                    ),
                }
            )

        return self.async_show_form(
            step_id="init",
            data_schema=schema,
            errors=errors,
        )
