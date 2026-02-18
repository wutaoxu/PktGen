"""Tests for IP-in-IP (IP Encapsulation) protocol."""

import pytest

from src.core.protocol.ip_in_ip import IPinIPProtocol


class TestIPinIPProtocol:
    """Test IP-in-IP protocol implementation."""

    def test_create_default(self) -> None:
        """Test creating IP-in-IP protocol with default values."""
        ipip = IPinIPProtocol()
        assert ipip.name == "IP-in-IP"
        assert ipip.fields["protocol"] == 4  # IP-in-IP protocol number
        assert ipip.fields["inner_protocol"] == "IP"

    def test_create_with_ipv6(self) -> None:
        """Test creating IP-in-IP with IPv6 inner protocol."""
        ipip = IPinIPProtocol(inner_protocol="IPv6")
        assert ipip.fields["inner_protocol"] == "IPv6"

    def test_protocol_number_property(self) -> None:
        """Test protocol number property."""
        ipip = IPinIPProtocol()
        assert ipip.protocol_number == 4
        assert IPinIPProtocol.IP_PROTOCOL_NUMBER == 4

    def test_inner_protocol_property(self) -> None:
        """Test inner protocol property."""
        ipip = IPinIPProtocol(inner_protocol="IPv6")
        assert ipip.inner_protocol == "IPv6"

    def test_validate_fields_valid(self) -> None:
        """Test field validation with valid values."""
        ipip = IPinIPProtocol()
        assert ipip.validate_fields() is True

        ipip_ipv6 = IPinIPProtocol(inner_protocol="IPv6")
        assert ipip_ipv6.validate_fields() is True

    def test_validate_fields_invalid_protocol(self) -> None:
        """Test field validation with invalid protocol number."""
        ipip = IPinIPProtocol()
        ipip.fields["protocol"] = 99  # Wrong protocol number
        with pytest.raises(ValueError) as exc_info:
            ipip.validate_fields()
        assert "must be 4" in str(exc_info.value)

    def test_validate_fields_invalid_inner_protocol(self) -> None:
        """Test field validation with invalid inner protocol."""
        ipip = IPinIPProtocol(inner_protocol="TCP")
        with pytest.raises(ValueError) as exc_info:
            ipip.validate_fields()
        assert "Unsupported inner protocol" in str(exc_info.value)

    def test_to_scapy_command(self) -> None:
        """Test Scapy command generation."""
        ipip = IPinIPProtocol()
        cmd = ipip.to_scapy_command()
        assert cmd == "IP(proto=4)"

    def test_encapsulate(self) -> None:
        """Test encapsulation (no additional header)."""
        ipip = IPinIPProtocol()
        inner_data = b"Inner IP packet"
        encapsulated = ipip.encapsulate(inner_data)

        # IP-in-IP doesn't add any headers, just passes through
        assert encapsulated == inner_data
        assert len(encapsulated) == len(inner_data)

    def test_get_tunnel_info(self) -> None:
        """Test getting tunnel information."""
        ipip = IPinIPProtocol(inner_protocol="IPv6")
        info = ipip.get_tunnel_info()

        assert info["type"] == "IP-in-IP"
        assert info["protocol_number"] == 4
        assert info["inner_protocol"] == "IPv6"
        assert info["has_tunnel_header"] is False

    def test_is_valid_inner_packet_ipv4(self) -> None:
        """Test validation of inner IPv4 packet."""
        # Valid IPv4 packet (version = 4)
        ipv4_packet = bytes([0x45, 0x00, 0x00, 0x3C])  # Version 4, IHL 5
        assert IPinIPProtocol.is_valid_inner_packet(ipv4_packet) is True

    def test_is_valid_inner_packet_ipv6(self) -> None:
        """Test validation of inner IPv6 packet."""
        # Valid IPv6 packet (version = 6)
        ipv6_packet = bytes([0x60, 0x00, 0x00, 0x00])  # Version 6
        assert IPinIPProtocol.is_valid_inner_packet(ipv6_packet) is True

    def test_is_valid_inner_packet_invalid(self) -> None:
        """Test validation of invalid packet."""
        # Invalid packet (version = 5)
        invalid_packet = bytes([0x50, 0x00, 0x00, 0x00])
        assert IPinIPProtocol.is_valid_inner_packet(invalid_packet) is False

        # Empty packet
        assert IPinIPProtocol.is_valid_inner_packet(b"") is False

    def test_is_valid_inner_packet_various_versions(self) -> None:
        """Test validation with various IP versions."""
        # Test versions 0-15 (only 4 and 6 are valid)
        for version in range(16):
            first_byte = (version << 4) | 0x0F  # Version in high nibble
            packet = bytes([first_byte])
            expected = version in [4, 6]
            result = IPinIPProtocol.is_valid_inner_packet(packet)
            assert result == expected, f"Version {version} should be {'valid' if expected else 'invalid'}"
