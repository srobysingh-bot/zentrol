"""Base adapter for Zentrol device adapters.

Production-grade base class with:
- Capability declarations
- Command validation before execution
- Timeout handling
- Device offline detection
- Structured logging
"""

from __future__ import annotations

import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Any

from homeassistant.core import HomeAssistant

from ..helpers.errors import CommandNotSupported, DeviceUnavailable

_LOGGER = logging.getLogger(__name__)

# Default timeout for device operations (seconds)
DEFAULT_TIMEOUT = 10.0


class BaseAdapter(ABC):
    """Abstract base class for all device adapters.

    Each device type implements this interface to translate
    universal Zentrol commands into device-specific actions.

    Subclasses MUST define:
    - capabilities: dict declaring supported feature flags
    - supported_commands: set of command strings this adapter handles
    """

    # Subclasses MUST override these
    capabilities: dict[str, bool] = {
        "power": False,
        "volume": False,
        "mute": False,
        "navigation": False,
        "media_controls": False,
        "apps": False,
        "text_input": False,
        "source_select": False,
    }

    supported_commands: set[str] = set()

    def __init__(self, hass: HomeAssistant, config: dict[str, Any]) -> None:
        """Initialize the adapter."""
        self.hass = hass
        self.config = config
        self._available = False
        self._timeout = config.get("timeout", DEFAULT_TIMEOUT)

    @property
    def available(self) -> bool:
        """Return whether the device is available."""
        return self._available

    def supports(self, command: str) -> bool:
        """Check if this adapter supports a given command.

        Used for command validation before execution.
        """
        return command.strip().lower() in self.supported_commands

    def get_capabilities(self) -> dict[str, bool]:
        """Return capability flags for this adapter.

        UI uses this to show/hide buttons dynamically.
        """
        return dict(self.capabilities)

    @abstractmethod
    async def connect(self) -> bool:
        """Establish connection to the device. Return True on success."""

    @abstractmethod
    async def disconnect(self) -> None:
        """Disconnect from the device."""

    @abstractmethod
    def translate(self, command: str) -> Any:
        """Translate a universal command to device-specific format.

        Args:
            command: A universal command string from the command registry.

        Returns:
            Device-specific command representation.

        Raises:
            CommandNotSupported: If command is not supported by this adapter.
        """

    @abstractmethod
    async def execute(self, translated_command: Any) -> bool:
        """Execute a translated command on the device.

        Args:
            translated_command: Output from translate().

        Returns:
            True if command was executed successfully.
        """

    async def send_command(self, command: str) -> bool:
        """Translate and execute a command. Full pipeline with validation.

        Validates command support before execution.
        Wraps execution in timeout.
        """
        command_lower = command.strip().lower()

        # Command validation — check adapter support before execute
        if not self.supports(command_lower):
            raise CommandNotSupported(
                f"Command '{command}' is not supported by {self.__class__.__name__}"
            )

        # Device offline detection
        if not self._available:
            _LOGGER.warning(
                "Device not available, attempting reconnect before command '%s'",
                command,
            )
            connected = await self.connect()
            if not connected:
                raise DeviceUnavailable(
                    f"Device offline — cannot execute '{command}'"
                )

        try:
            translated = self.translate(command_lower)
            # Timeout handling
            result = await asyncio.wait_for(
                self.execute(translated),
                timeout=self._timeout,
            )
            if result:
                _LOGGER.debug(
                    "Command '%s' executed successfully on %s",
                    command,
                    self.__class__.__name__,
                )
            return result
        except asyncio.TimeoutError:
            _LOGGER.error(
                "Command '%s' timed out after %.1fs on %s",
                command,
                self._timeout,
                self.__class__.__name__,
            )
            self._available = False
            return False
        except CommandNotSupported:
            _LOGGER.warning(
                "Command '%s' not supported by %s adapter",
                command,
                self.__class__.__name__,
            )
            raise
        except Exception:
            _LOGGER.exception(
                "Error executing command '%s' on %s adapter",
                command,
                self.__class__.__name__,
            )
            return False

    @abstractmethod
    async def launch_app(self, app_id: str) -> bool:
        """Launch an application on the device.

        Args:
            app_id: Application identifier (package name, URL, etc.).

        Returns:
            True if app was launched successfully.
        """

    @abstractmethod
    async def get_state(self) -> dict[str, Any]:
        """Get current device state.

        Returns:
            Dictionary with state info (power, volume, active_app, etc.).
        """

    async def turn_on(self) -> bool:
        """Turn on the device."""
        return await self.send_command("power_on")

    async def turn_off(self) -> bool:
        """Turn off the device."""
        return await self.send_command("power_off")
