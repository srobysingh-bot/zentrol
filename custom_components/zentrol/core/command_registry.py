"""Command Registry for Zentrol — universal command set."""

from __future__ import annotations

from enum import Enum


class CommandCategory(str, Enum):
    """Categories for grouping commands."""

    POWER = "power"
    VOLUME = "volume"
    NAVIGATION = "navigation"
    MEDIA = "media"
    APPS = "apps"
    INPUT = "input"
    SYSTEM = "system"


class Command(str, Enum):
    """Universal command set — standard API across all devices."""

    # Power
    POWER = "power"
    POWER_ON = "power_on"
    POWER_OFF = "power_off"

    # Volume
    VOLUME_UP = "volume_up"
    VOLUME_DOWN = "volume_down"
    MUTE = "mute"

    # Navigation
    HOME = "home"
    BACK = "back"
    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"
    SELECT = "select"
    MENU = "menu"

    # Media controls
    PLAY = "play"
    PAUSE = "pause"
    PLAY_PAUSE = "play_pause"
    STOP = "stop"
    REWIND = "rewind"
    FAST_FORWARD = "fast_forward"
    NEXT = "next"
    PREVIOUS = "previous"

    # Apps
    NETFLIX = "netflix"
    YOUTUBE = "youtube"
    PRIME_VIDEO = "prime_video"
    DISNEY_PLUS = "disney_plus"
    SPOTIFY = "spotify"
    PLEX = "plex"
    KODI = "kodi"

    # Input
    CHANNEL_UP = "channel_up"
    CHANNEL_DOWN = "channel_down"
    INPUT_SOURCE = "input_source"

    # System
    SETTINGS = "settings"
    SLEEP = "sleep"
    NOTIFICATIONS = "notifications"


# Map commands to categories
COMMAND_CATEGORIES: dict[CommandCategory, list[Command]] = {
    CommandCategory.POWER: [
        Command.POWER,
        Command.POWER_ON,
        Command.POWER_OFF,
    ],
    CommandCategory.VOLUME: [
        Command.VOLUME_UP,
        Command.VOLUME_DOWN,
        Command.MUTE,
    ],
    CommandCategory.NAVIGATION: [
        Command.HOME,
        Command.BACK,
        Command.UP,
        Command.DOWN,
        Command.LEFT,
        Command.RIGHT,
        Command.SELECT,
        Command.MENU,
    ],
    CommandCategory.MEDIA: [
        Command.PLAY,
        Command.PAUSE,
        Command.PLAY_PAUSE,
        Command.STOP,
        Command.REWIND,
        Command.FAST_FORWARD,
        Command.NEXT,
        Command.PREVIOUS,
    ],
    CommandCategory.APPS: [
        Command.NETFLIX,
        Command.YOUTUBE,
        Command.PRIME_VIDEO,
        Command.DISNEY_PLUS,
        Command.SPOTIFY,
        Command.PLEX,
        Command.KODI,
    ],
    CommandCategory.INPUT: [
        Command.CHANNEL_UP,
        Command.CHANNEL_DOWN,
        Command.INPUT_SOURCE,
    ],
    CommandCategory.SYSTEM: [
        Command.SETTINGS,
        Command.SLEEP,
        Command.NOTIFICATIONS,
    ],
}


def get_all_commands() -> list[str]:
    """Return all command values as strings."""
    return [cmd.value for cmd in Command]


def get_commands_by_category(category: CommandCategory) -> list[Command]:
    """Return commands belonging to a category."""
    return COMMAND_CATEGORIES.get(category, [])


def is_valid_command(command: str) -> bool:
    """Check if a string is a valid command."""
    try:
        Command(command)
        return True
    except ValueError:
        return False


def get_command(command: str) -> Command:
    """Get Command enum from string, case-insensitive."""
    command_lower = command.strip().lower()
    try:
        return Command(command_lower)
    except ValueError as err:
        raise ValueError(
            f"Unknown command: {command}. Valid commands: {get_all_commands()}"
        ) from err
