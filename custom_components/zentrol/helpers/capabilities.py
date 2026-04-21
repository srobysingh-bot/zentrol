"""Device capability declarations for Zentrol."""

from __future__ import annotations

from ..const import (
    DEVICE_TYPE_ANDROID_TV,
    DEVICE_TYPE_DENON_AVR,
    DEVICE_TYPE_FIRETV,
    DEVICE_TYPE_GENERIC,
    DEVICE_TYPE_LG_WEBOS,
    DEVICE_TYPE_SAMSUNG_TV,
)

# Capability flags
CAP_POWER = "power"
CAP_VOLUME = "volume"
CAP_MUTE = "mute"
CAP_NAVIGATION = "navigation"
CAP_MEDIA_CONTROLS = "media_controls"
CAP_APP_LAUNCH = "app_launch"
CAP_TEXT_INPUT = "text_input"
CAP_SOURCE_SELECT = "source_select"

# Per device-type capabilities
DEVICE_CAPABILITIES: dict[str, list[str]] = {
    DEVICE_TYPE_FIRETV: [
        CAP_POWER,
        CAP_VOLUME,
        CAP_MUTE,
        CAP_NAVIGATION,
        CAP_MEDIA_CONTROLS,
        CAP_APP_LAUNCH,
        CAP_TEXT_INPUT,
    ],
    DEVICE_TYPE_ANDROID_TV: [
        CAP_POWER,
        CAP_VOLUME,
        CAP_MUTE,
        CAP_NAVIGATION,
        CAP_MEDIA_CONTROLS,
        CAP_APP_LAUNCH,
        CAP_TEXT_INPUT,
    ],
    DEVICE_TYPE_LG_WEBOS: [
        CAP_POWER,
        CAP_VOLUME,
        CAP_MUTE,
        CAP_NAVIGATION,
        CAP_MEDIA_CONTROLS,
        CAP_APP_LAUNCH,
        CAP_SOURCE_SELECT,
    ],
    DEVICE_TYPE_SAMSUNG_TV: [
        CAP_POWER,
        CAP_VOLUME,
        CAP_MUTE,
        CAP_NAVIGATION,
        CAP_MEDIA_CONTROLS,
        CAP_APP_LAUNCH,
        CAP_SOURCE_SELECT,
    ],
    DEVICE_TYPE_DENON_AVR: [
        CAP_POWER,
        CAP_VOLUME,
        CAP_MUTE,
        CAP_SOURCE_SELECT,
    ],
    DEVICE_TYPE_GENERIC: [
        CAP_POWER,
        CAP_VOLUME,
        CAP_MUTE,
        CAP_NAVIGATION,
        CAP_MEDIA_CONTROLS,
    ],
}


def get_capabilities(device_type: str) -> list[str]:
    """Get capability list for a device type."""
    return DEVICE_CAPABILITIES.get(device_type, [])


def has_capability(device_type: str, capability: str) -> bool:
    """Check if a device type has a specific capability."""
    return capability in get_capabilities(device_type)
