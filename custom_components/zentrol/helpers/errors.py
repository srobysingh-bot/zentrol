"""Custom error classes for Zentrol."""

from __future__ import annotations


class ZentrolError(Exception):
    """Base exception for Zentrol."""


class DeviceUnavailable(ZentrolError):
    """Raised when a device cannot be reached."""


class CommandNotSupported(ZentrolError):
    """Raised when a command is not supported by the device adapter."""


class AdapterNotFound(ZentrolError):
    """Raised when no adapter exists for the given device type."""


class InvalidConfig(ZentrolError):
    """Raised when configuration is invalid."""


class ConnectionFailed(ZentrolError):
    """Raised when connection to device fails."""
