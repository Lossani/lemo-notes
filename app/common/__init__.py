"""Common utilities and configuration.

This module contains shared utilities, settings, and configuration
used across the application.
"""

from .settings import Settings, get_settings

__all__ = [
    # Settings
    "Settings",
    "get_settings",
]
