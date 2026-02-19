"""Tests for type converters utility module."""

import pytest

from src.core.utils.type_converters import FieldTypeConverter


class TestFieldTypeConverter:
    """Test FieldTypeConverter functionality."""

    def test_to_int_with_integer(self) -> None:
        """Test converting integer to int."""
        result = FieldTypeConverter.to_int(42)
        assert result == 42

    def test_to_int_with_string(self) -> None:
        """Test converting string to int."""
        result = FieldTypeConverter.to_int("123")
        assert result == 123

    def test_to_int_with_hex_string(self) -> None:
        """Test converting hex string to int."""
        result = FieldTypeConverter.to_int("0xFF")
        assert result == 255

    def test_to_int_with_none(self) -> None:
        """Test converting None returns default."""
        result = FieldTypeConverter.to_int(None, default=100)
        assert result == 100

    def test_to_int_with_invalid_string(self) -> None:
        """Test converting invalid string returns default."""
        result = FieldTypeConverter.to_int("not_a_number", default=50)
        assert result == 50

    def test_to_hex_string_with_int(self) -> None:
        """Test converting int to hex string."""
        result = FieldTypeConverter.to_hex_string(255)
        assert result == "0x00ff"

    def test_to_hex_string_with_string(self) -> None:
        """Test converting string to hex string."""
        result = FieldTypeConverter.to_hex_string("255")
        assert result == "0x00ff"

    def test_to_hex_string_without_prefix(self) -> None:
        """Test converting to hex without prefix."""
        result = FieldTypeConverter.to_hex_string(255, prefix=False)
        assert result == "00ff"

    def test_normalize_mac_standard(self) -> None:
        """Test normalizing standard MAC address."""
        result = FieldTypeConverter.normalize_mac("00:11:22:33:44:55")
        assert result == "00:11:22:33:44:55"

    def test_normalize_mac_uppercase(self) -> None:
        """Test normalizing uppercase MAC address."""
        result = FieldTypeConverter.normalize_mac("AA:BB:CC:DD:EE:FF")
        assert result == "aa:bb:cc:dd:ee:ff"

    def test_normalize_mac_with_dashes(self) -> None:
        """Test normalizing MAC with dashes."""
        result = FieldTypeConverter.normalize_mac("00-11-22-33-44-55")
        assert result == "00:11:22:33:44:55"

    def test_normalize_mac_no_separators(self) -> None:
        """Test normalizing MAC without separators."""
        result = FieldTypeConverter.normalize_mac("001122334455")
        assert result == "00:11:22:33:44:55"

    def test_normalize_mac_with_dots(self) -> None:
        """Test normalizing MAC with dots."""
        result = FieldTypeConverter.normalize_mac("0011.2233.4455")
        assert result == "00:11:22:33:44:55"

    def test_normalize_mac_invalid_length(self) -> None:
        """Test normalizing invalid MAC returns original."""
        result = FieldTypeConverter.normalize_mac("00:11:22")
        assert result == "00:11:22"

    def test_is_auto_calculated_ip_len(self) -> None:
        """Test checking if IP len is auto-calculated."""
        result = FieldTypeConverter.is_auto_calculated("len", "IP")
        assert result is True

    def test_is_auto_calculated_ip_chksum(self) -> None:
        """Test checking if IP chksum is auto-calculated."""
        result = FieldTypeConverter.is_auto_calculated("chksum", "IP")
        assert result is True

    def test_is_auto_calculated_tcp_chksum(self) -> None:
        """Test checking if TCP chksum is auto-calculated."""
        result = FieldTypeConverter.is_auto_calculated("chksum", "TCP")
        assert result is True

    def test_is_auto_calculated_not_auto(self) -> None:
        """Test checking non-auto-calculated field."""
        result = FieldTypeConverter.is_auto_calculated("ttl", "IP")
        assert result is False

    def test_is_auto_calculated_unknown_protocol(self) -> None:
        """Test checking auto for unknown protocol."""
        result = FieldTypeConverter.is_auto_calculated("field", "UNKNOWN")
        assert result is False

    def test_complete_workflow(self) -> None:
        """Test complete type conversion workflow."""
        # Simulate GUI input processing
        mac_input = "00-11-22-33-44-55"
        normalized_mac = FieldTypeConverter.normalize_mac(mac_input)
        assert normalized_mac == "00:11:22:33:44:55"
        
        # Hex string to int
        hex_input = "0x0800"
        int_value = FieldTypeConverter.to_int(hex_input)
        assert int_value == 2048
        
        # Convert back to hex
        hex_output = FieldTypeConverter.to_hex_string(int_value)
        assert hex_output == "0x0800"
        
        # Check auto-calculated
        is_auto = FieldTypeConverter.is_auto_calculated("chksum", "IP")
        assert is_auto is True
