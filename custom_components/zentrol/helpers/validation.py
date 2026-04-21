"""Input validation helpers for Zentrol."""

from __future__ import annotations

import re
from typing import Any

from ..const import SUPPORTED_DEVICE_TYPES
from .errors import InvalidConfig


def validate_host(host: str) -> str:
    """Validate and return a cleaned host/IP string."""
    host = host.strip()
    if not host:
        raise InvalidConfig("Host cannot be empty")

    # Basic IP validation
    ip_pattern = re.compile(
        r"^(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}"
        r"(?:25[0-5]|2[0-4]\d|[01]?\d\d?)$"
    )
    # Basic hostname validation
    hostname_pattern = re.compile(
        r"^(?!-)[A-Za-z0-9-]{1,63}(?<!-)(\.[A-Za-z0-9-]{1,63})*$"
    )

    if not ip_pattern.match(host) and not hostname_pattern.match(host):
        raise InvalidConfig(f"Invalid host: {host}")

    return host


def validate_port(port: Any) -> int:
    """Validate and return a port number."""
    try:
        port = int(port)
    except (TypeError, ValueError) as err:
        raise InvalidConfig(f"Invalid port: {port}") from err

    if not 1 <= port <= 65535:
        raise InvalidConfig(f"Port out of range: {port}")

    return port


def validate_device_type(device_type: str) -> str:
    """Validate device type is supported."""
    if device_type not in SUPPORTED_DEVICE_TYPES:
        raise InvalidConfig(
            f"Unsupported device type: {device_type}. "
            f"Supported: {list(SUPPORTED_DEVICE_TYPES.keys())}"
        )
    return device_type


def validate_command(command: str) -> str:
    """Validate a command string."""
    command = command.strip().lower()
    if not command:
        raise InvalidConfig("Command cannot be empty")
    if not re.match(r"^[a-z0-9_]+$", command):
        raise InvalidConfig(
            f"Invalid command format: {command}. Use lowercase alphanumeric and underscores."
        )
    return command
