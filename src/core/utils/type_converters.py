"""Type conversion utilities for protocol fields.

This module provides utilities for converting field values between
different formats (GUI strings, protocol integers, etc.).
"""

from typing import Union, Optional


class FieldTypeConverter:
    """Convert field values between GUI and protocol formats."""

    @staticmethod
    def to_int(value: Union[str, int, None], default: int = 0) -> int:
        """Convert value to integer, handling hex strings.

        Args:
            value: Value to convert (string or int)
            default: Default value if conversion fails

        Returns:
            Integer value
        """
        if value is None:
            return default
        if isinstance(value, int):
            return value
        if isinstance(value, str):
            try:
                return int(value, 0)  # Auto-detect base (0x prefix or decimal)
            except ValueError:
                return default
        return default

    @staticmethod
    def to_hex_string(value: Union[str, int], prefix: bool = True) -> str:
        """Convert value to hexadecimal string.

        Args:
            value: Value to convert
            prefix: Whether to include '0x' prefix

        Returns:
            Hexadecimal string
        """
        int_val = FieldTypeConverter.to_int(value, 0)
        if prefix:
            return f"0x{int_val:04x}"
        return f"{int_val:04x}"

    @staticmethod
    def normalize_mac(mac: str) -> str:
        """Normalize MAC address to aa:bb:cc:dd:ee:ff format.

        Args:
            mac: MAC address string (may use : or - separators)

        Returns:
            Normalized MAC address with : separators
        """
        # Remove any separators and whitespace
        clean = mac.replace(":", "").replace("-", "").replace(".", "").strip()
        # Convert to lowercase and insert colons
        clean = clean.lower()
        if len(clean) != 12:
            return mac  # Return original if invalid
        return ":".join(clean[i : i + 2] for i in range(0, 12, 2))

    @staticmethod
    def is_auto_calculated(field_name: str, protocol_name: str) -> bool:
        """Check if a field is auto-calculated for a protocol.

        Args:
            field_name: Name of the field
            protocol_name: Name of the protocol

        Returns:
            True if field is auto-calculated
        """
        from src.core.config import AUTO_CALCULATED_FIELDS

        protocol_fields = getattr(AUTO_CALCULATED_FIELDS, protocol_name.upper(), set())
        return field_name in protocol_fields
