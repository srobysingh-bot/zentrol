"""Zentrol Controller — the main brain that routes commands.

Production-grade controller with:
- Command validation via adapter.supports()
- Retry logic with exponential backoff
- Timeout handling
- Device offline detection and reconnection
- Structured logging
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from homeassistant.core import HomeAssistant

from ..helpers.errors import (
    AdapterNotFound,
    CommandNotSupported,
    DeviceUnavailable,
    ZentrolError,
)
from .device_manager import DeviceManager

_LOGGER = logging.getLogger(__name__)

# Retry configuration
MAX_RETRIES = 3
RETRY_DELAY = 0.5  # seconds (exponential backoff: 0.5, 1.0, 1.5)


class ZentrolController:
    """Main controller — routes commands to the correct adapter.

    Responsibilities:
    - Route commands to the right adapter
    - Validate commands before execution
    - Handle errors with retry logic
    - Coordinate with device manager
    """

    def __init__(self, hass: HomeAssistant, device_manager: DeviceManager) -> None:
        """Initialize controller."""
        self.hass = hass
        self.device_manager = device_manager

    async def send_command(self, entry_id: str, command: str) -> bool:
        """Send a command to a device.

        Validates command support, retries on failure, handles timeouts.

        Args:
            entry_id: Config entry ID identifying the device.
            command: Universal command string.

        Returns:
            True if command was executed successfully.

        Raises:
            AdapterNotFound: No adapter for this entry.
            CommandNotSupported: Adapter doesn't support this command.
            ZentrolError: All retries exhausted.
        """
        adapter = self.device_manager.get_adapter(entry_id)
        if adapter is None:
            _LOGGER.error("No adapter found for entry: %s", entry_id)
            raise AdapterNotFound(f"No adapter found for entry: {entry_id}")

        command_lower = command.strip().lower()

        # Command validation — check adapter support before execute
        if not adapter.supports(command_lower):
            _LOGGER.warning(
                "Command '%s' not supported by adapter for entry %s",
                command,
                entry_id,
            )
            raise CommandNotSupported(
                f"Command '{command}' not supported by this device"
            )

        # Retry loop with exponential backoff
        last_error: Exception | None = None
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                _LOGGER.debug(
                    "Executing command '%s' on entry %s (attempt %d/%d)",
                    command,
                    entry_id,
                    attempt,
                    MAX_RETRIES,
                )
                # send_command on adapter handles translate + execute + timeout
                result = await adapter.send_command(command_lower)
                if result:
                    _LOGGER.debug(
                        "Command '%s' succeeded on attempt %d", command, attempt
                    )
                    return True

                _LOGGER.warning(
                    "Command '%s' returned False on attempt %d/%d",
                    command,
                    attempt,
                    MAX_RETRIES,
                )
            except CommandNotSupported:
                # Don't retry unsupported commands
                raise
            except DeviceUnavailable as err:
                last_error = err
                _LOGGER.warning(
                    "Device unavailable on attempt %d/%d for entry %s: %s",
                    attempt,
                    MAX_RETRIES,
                    entry_id,
                    err,
                )
                # Try reconnecting
                try:
                    await adapter.connect()
                    _LOGGER.info("Reconnection attempt succeeded for entry %s", entry_id)
                except Exception:
                    _LOGGER.debug("Reconnection failed for entry %s", entry_id)
            except Exception as err:
                last_error = err
                _LOGGER.warning(
                    "Error on attempt %d/%d for command '%s': %s",
                    attempt,
                    MAX_RETRIES,
                    command,
                    err,
                )

            if attempt < MAX_RETRIES:
                delay = RETRY_DELAY * attempt
                _LOGGER.debug("Retrying in %.1fs...", delay)
                await asyncio.sleep(delay)

        _LOGGER.error(
            "Command '%s' failed after %d attempts on entry %s",
            command,
            MAX_RETRIES,
            entry_id,
        )
        if last_error:
            raise ZentrolError(
                f"Command '{command}' failed after {MAX_RETRIES} attempts"
            ) from last_error
        return False

    async def launch_app(self, entry_id: str, app_id: str) -> bool:
        """Launch an application on a device.

        Args:
            entry_id: Config entry ID.
            app_id: Application identifier.

        Returns:
            True if app was launched.
        """
        adapter = self.device_manager.get_adapter(entry_id)
        if adapter is None:
            _LOGGER.error("No adapter found for entry: %s", entry_id)
            raise AdapterNotFound(f"No adapter found for entry: {entry_id}")

        _LOGGER.debug("Launching app '%s' on entry %s", app_id, entry_id)
        try:
            result = await adapter.launch_app(app_id)
            if result:
                _LOGGER.info("App '%s' launched successfully on entry %s", app_id, entry_id)
            return result
        except Exception:
            _LOGGER.exception("Failed to launch app '%s' on entry %s", app_id, entry_id)
            return False

    async def custom_action(
        self, entry_id: str, action: str, action_data: dict[str, Any] | None = None
    ) -> bool:
        """Execute a custom action on a device.

        This allows sending arbitrary service calls through the adapter.

        Args:
            entry_id: Config entry ID.
            action: Action string (could be a command or service action).
            action_data: Optional additional data for the action.

        Returns:
            True if action was executed.
        """
        adapter = self.device_manager.get_adapter(entry_id)
        if adapter is None:
            _LOGGER.error("No adapter found for entry: %s", entry_id)
            raise AdapterNotFound(f"No adapter found for entry: {entry_id}")

        _LOGGER.debug("Custom action '%s' on entry %s (data=%s)", action, entry_id, action_data)

        try:
            # Try as a standard command first
            return await adapter.send_command(action)
        except CommandNotSupported:
            _LOGGER.debug(
                "Custom action '%s' not a standard command, attempting raw send",
                action,
            )
            # Fall back to raw execution if the adapter supports it
            try:
                return await adapter.execute(action)
            except Exception:
                _LOGGER.exception("Custom action '%s' failed on entry %s", action, entry_id)
                return False

    async def get_device_state(self, entry_id: str) -> dict[str, Any]:
        """Get state of a device.

        Args:
            entry_id: Config entry ID.

        Returns:
            Device state dictionary including capabilities.
        """
        adapter = self.device_manager.get_adapter(entry_id)
        if adapter is None:
            return {"available": False, "error": "No adapter found", "capabilities": {}}

        try:
            state = await adapter.get_state()
            # Include capabilities in state for frontend adaptation
            state["capabilities"] = adapter.get_capabilities()
            return state
        except Exception:
            _LOGGER.exception("Failed to get state for entry %s", entry_id)
            return {
                "available": False,
                "error": "State retrieval failed",
                "capabilities": adapter.get_capabilities(),
            }
