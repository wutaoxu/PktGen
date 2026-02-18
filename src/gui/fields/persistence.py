"""Field persistence management for protocol configuration.

Handles saving and loading user default values for protocol fields.
"""

import json
import os
from typing import Any, Dict, Optional


class FieldPersistence:
    """Manage persistence of field values."""

    def __init__(self, config_dir: str = "src/config"):
        """Initialize persistence manager.

        Args:
            config_dir: Directory for configuration files
        """
        self.config_dir = config_dir
        self._defaults: Dict[str, Dict[str, Any]] = {}
        self._load_defaults()

    def _get_defaults_file(self) -> str:
        """Get path to defaults file."""
        return os.path.join(self.config_dir, "user_defaults.json")

    def _load_defaults(self) -> None:
        """Load user-saved default values."""
        defaults_file = self._get_defaults_file()
        if os.path.exists(defaults_file):
            try:
                with open(defaults_file, "r", encoding="utf-8") as f:
                    self._defaults = json.load(f)
            except (json.JSONDecodeError, IOError):
                self._defaults = {}

    def save_defaults(self) -> None:
        """Save user default values to file."""
        defaults_file = self._get_defaults_file()
        os.makedirs(self.config_dir, exist_ok=True)
        with open(defaults_file, "w", encoding="utf-8") as f:
            json.dump(self._defaults, f, indent=2, ensure_ascii=False)

    def get_default(self, protocol_name: str, field_name: str) -> Optional[Any]:
        """Get default value for a field.

        Args:
            protocol_name: Name of the protocol
            field_name: Name of the field

        Returns:
            Default value or None if not set
        """
        return self._defaults.get(protocol_name, {}).get(field_name)

    def set_default(self, protocol_name: str, field_name: str, value: Any) -> None:
        """Set default value for a field.

        Args:
            protocol_name: Name of the protocol
            field_name: Name of the field
            value: Default value to set
        """
        if protocol_name not in self._defaults:
            self._defaults[protocol_name] = {}
        self._defaults[protocol_name][field_name] = value

    def get_protocol_defaults(self, protocol_name: str) -> Dict[str, Any]:
        """Get all default values for a protocol.

        Args:
            protocol_name: Name of the protocol

        Returns:
            Dictionary of field defaults
        """
        return self._defaults.get(protocol_name, {}).copy()
