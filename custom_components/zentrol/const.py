"""Constants for the Zentrol integration."""

from __future__ import annotations

DOMAIN = "zentrol"
NAME = "Zentrol"
VERSION = "1.0.0"

# Platforms
PLATFORMS: list[str] = ["remote", "media_player"]

# Config keys
CONF_DEVICE_TYPE = "device_type"
CONF_DEVICE_NAME = "device_name"
CONF_HOST = "host"
CONF_PORT = "port"
CONF_ENTITY_ID = "entity_id"
CONF_SETUP_MODE = "setup_mode"
CONF_CAPABILITIES = "capabilities"

# Setup modes
SETUP_MODE_EXISTING = "existing"
SETUP_MODE_MANUAL = "manual"

# Default values
DEFAULT_PORT = 5555
DEFAULT_NAME = "Zentrol Device"

# Supported device types
DEVICE_TYPE_FIRETV = "firetv"
DEVICE_TYPE_ANDROID_TV = "android_tv"
DEVICE_TYPE_LG_WEBOS = "lg_webos"
DEVICE_TYPE_SAMSUNG_TV = "samsung_tv"
DEVICE_TYPE_DENON_AVR = "denon_avr"
DEVICE_TYPE_GENERIC = "generic"

SUPPORTED_DEVICE_TYPES: dict[str, str] = {
    DEVICE_TYPE_FIRETV: "Amazon Fire TV",
    DEVICE_TYPE_ANDROID_TV: "Android TV",
    DEVICE_TYPE_LG_WEBOS: "LG webOS TV",
    DEVICE_TYPE_SAMSUNG_TV: "Samsung TV",
    DEVICE_TYPE_DENON_AVR: "Denon AVR",
    DEVICE_TYPE_GENERIC: "Generic Remote",
}

# Services
SERVICE_SEND_COMMAND = "send_command"
SERVICE_LAUNCH_APP = "launch_app"
SERVICE_CUSTOM_ACTION = "custom_action"

# Attributes
ATTR_COMMAND = "command"
ATTR_ENTITY_ID = "entity_id"
ATTR_APP_ID = "app_id"
ATTR_APP_NAME = "app_name"
ATTR_ACTION = "action"
ATTR_ACTION_DATA = "action_data"

# Coordinator
SCAN_INTERVAL = 30
