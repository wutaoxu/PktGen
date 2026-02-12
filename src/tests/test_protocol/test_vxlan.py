"""Tests for VXLAN protocol implementation."""

import pytest

from src.core.protocol.vxlan import VXLANProtocol


class TestVXLANProtocol:
    """Test suite for VXLANProtocol class."""

    def test_create_vxlan_with_default_values(self) -> None:
        """Test creating VXLAN with default values."""
        vxlan = VXLANProtocol()
        assert vxlan.name == "VXLAN"
        assert vxlan.fields["vni"] == 0
        assert vxlan.fields["src_port"] == 4789
        assert vxlan.fields["dst_port"] == 4789
        assert vxlan.fields["flags"] == 0x08

    def test_create_vxlan_with_custom_vni(self) -> None:
        """Test creating VXLAN with custom VNI."""
        vxlan = VXLANProtocol(vni=12345)
        assert vxlan.fields["vni"] == 12345

    def test_create_vxlan_with_custom_ports(self) -> None:
        """Test creating VXLAN with custom ports."""
        vxlan = VXLANProtocol(vni=100, src_port=1234, dst_port=5678)
        assert vxlan.fields["src_port"] == 1234
        assert vxlan.fields["dst_port"] == 5678

    def test_validate_fields_valid_vni(self) -> None:
        """Test validation with valid VNI."""
        vxlan = VXLANProtocol(vni=12345)
        assert vxlan.validate_fields() is True

    def test_validate_fields_vni_zero(self) -> None:
        """Test validation with VNI=0 (should be valid)."""
        vxlan = VXLANProtocol(vni=0)
        assert vxlan.validate_fields() is True

    def test_validate_fields_vni_max(self) -> None:
        """Test validation with maximum valid VNI."""
        vxlan = VXLANProtocol(vni=0xFFFFFF)  # Max 24-bit value
        assert vxlan.validate_fields() is True

    def test_validate_fields_invalid_vni_negative(self) -> None:
        """Test validation with negative VNI."""
        vxlan = VXLANProtocol(vni=-1)
        with pytest.raises(ValueError, match="VNI must be between 0 and 16777215"):
            vxlan.validate_fields()

    def test_validate_fields_invalid_vni_too_large(self) -> None:
        """Test validation with VNI exceeding 24 bits."""
        vxlan = VXLANProtocol(vni=0x1000000)  # 16777216, exceeds 24 bits
        with pytest.raises(ValueError, match="VNI must be between 0 and 16777215"):
            vxlan.validate_fields()

    def test_to_scapy_command_default(self) -> None:
        """Test Scapy command generation with default values."""
        vxlan = VXLANProtocol(vni=12345)
        cmd = vxlan.to_scapy_command()
        assert "VXLAN" in cmd
        assert "vni=12345" in cmd
        assert "flags=0x8" in cmd

    def test_to_scapy_command_with_inner(self) -> None:
        """Test Scapy command with inner protocol."""
        vxlan = VXLANProtocol(vni=100)
        cmd = vxlan.to_scapy_command()
        assert "VXLAN(vni=100, flags=0x8)" == cmd

    def test_encapsulate(self) -> None:
        """Test VXLAN encapsulation."""
        vxlan = VXLANProtocol(vni=12345)
        inner_data = b"inner packet data"
        result = vxlan.encapsulate(inner_data)

        # VXLAN header is 8 bytes
        assert len(result) == 8 + len(inner_data)
        # Check flags byte (I flag set = 0x08)
        assert result[0] == 0x08
        # Check VNI bytes (big-endian)
        vni_from_header = (result[4] << 16) | (result[5] << 8) | result[6]
        assert vni_from_header == 12345
        # Check data follows header
        assert result[8:] == inner_data

    def test_encapsulate_empty_data(self) -> None:
        """Test VXLAN encapsulation with empty data."""
        vxlan = VXLANProtocol(vni=0)
        result = vxlan.encapsulate(b"")
        assert len(result) == 8  # Just the header

    def test_vni_property(self) -> None:
        """Test VNI property getter and setter."""
        vxlan = VXLANProtocol()
        assert vxlan.vni == 0

        vxlan.vni = 99999
        assert vxlan.vni == 99999
        assert vxlan.fields["vni"] == 99999

    def test_udp_ports_property(self) -> None:
        """Test UDP ports property."""
        vxlan = VXLANProtocol(src_port=1111, dst_port=2222)
        assert vxlan.src_port == 1111
        assert vxlan.dst_port == 2222

    def test_get_udp_info(self) -> None:
        """Test get_udp_info method."""
        vxlan = VXLANProtocol(src_port=1234, dst_port=5678)
        udp_info = vxlan.get_udp_info()
        assert udp_info["src_port"] == 1234
        assert udp_info["dst_port"] == 5678
