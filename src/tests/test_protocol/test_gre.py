"""Tests for GRE (Generic Routing Encapsulation) protocol."""

import pytest

from src.core.protocol.gre import GREProtocol


class TestGREProtocol:
    """Test GRE protocol implementation."""

    def test_create_default(self) -> None:
        """Test creating GRE protocol with default values."""
        gre = GREProtocol()
        assert gre.name == "GRE"
        assert gre.fields["protocol_type"] == 0x0800  # IP
        assert gre.fields["flags"] == 0
        assert gre.fields["version"] == 0

    def test_create_with_protocol_type(self) -> None:
        """Test creating GRE with different protocol types."""
        # Test IPv6
        gre_ipv6 = GREProtocol(protocol_type="IPv6")
        assert gre_ipv6.fields["protocol_type"] == 0x86DD

        # Test PPP
        gre_ppp = GREProtocol(protocol_type="PPP")
        assert gre_ppp.fields["protocol_type"] == 0x880B

    def test_create_with_key(self) -> None:
        """Test creating GRE with tunnel key."""
        gre = GREProtocol(key=12345)
        assert gre.fields["key"] == 12345
        # Check flags: Key Present (0x2000)
        assert gre.fields["flags"] & 0x2000

    def test_create_with_sequence(self) -> None:
        """Test creating GRE with sequence number."""
        gre = GREProtocol(sequence=100)
        assert gre.fields["sequence"] == 100
        # Check flags: Sequence Present (0x1000)
        assert gre.fields["flags"] & 0x1000

    def test_create_with_checksum(self) -> None:
        """Test creating GRE with checksum."""
        gre = GREProtocol(checksum=0x1234)
        assert gre.fields["checksum"] == 0x1234
        # Check flags: Checksum Present (0x8000)
        assert gre.fields["flags"] & 0x8000

    def test_validate_fields_valid(self) -> None:
        """Test field validation with valid values."""
        gre = GREProtocol(protocol_type="IP")
        assert gre.validate_fields() is True

    def test_validate_fields_invalid_protocol(self) -> None:
        """Test field validation with invalid protocol."""
        # Create with invalid protocol type directly
        gre = GREProtocol()
        gre.fields["protocol_type"] = 0x9999  # Invalid
        with pytest.raises(ValueError):
            gre.validate_fields()

    def test_validate_fields_invalid_key(self) -> None:
        """Test field validation with invalid key."""
        gre = GREProtocol(key=0x1FFFFFFFF)  # Too large
        with pytest.raises(ValueError):
            gre.validate_fields()

    def test_to_scapy_command_basic(self) -> None:
        """Test Scapy command generation (basic)."""
        gre = GREProtocol()
        cmd = gre.to_scapy_command()
        assert "GRE(" in cmd
        assert "proto=0x800" in cmd

    def test_to_scapy_command_with_key(self) -> None:
        """Test Scapy command generation with key."""
        gre = GREProtocol(key=12345)
        cmd = gre.to_scapy_command()
        assert "key=12345" in cmd

    def test_to_scapy_command_with_sequence(self) -> None:
        """Test Scapy command generation with sequence."""
        gre = GREProtocol(sequence=100)
        cmd = gre.to_scapy_command()
        assert "seqence_number=100" in cmd

    def test_encapsulate_basic(self) -> None:
        """Test encapsulation with basic header (4 bytes)."""
        gre = GREProtocol()
        inner_data = b"Hello, World!"
        encapsulated = gre.encapsulate(inner_data)

        # GRE header is 4 bytes minimum
        assert len(encapsulated) == len(inner_data) + 4

    def test_encapsulate_with_key(self) -> None:
        """Test encapsulation with key (adds 4 bytes)."""
        gre = GREProtocol(key=0x12345678)
        inner_data = b"test"
        encapsulated = gre.encapsulate(inner_data)

        # GRE header: 4 bytes + key (4 bytes) = 8 bytes
        assert len(encapsulated) == len(inner_data) + 8

        # Verify key in header (big-endian)
        assert encapsulated[4:8] == b"\x12\x34\x56\x78"

    def test_encapsulate_with_checksum(self) -> None:
        """Test encapsulation with checksum (adds 4 bytes)."""
        gre = GREProtocol(checksum=0xABCD)
        inner_data = b"test"
        encapsulated = gre.encapsulate(inner_data)

        # GRE header: 4 bytes + checksum (2 bytes) + reserved (2 bytes) = 8 bytes
        assert len(encapsulated) == len(inner_data) + 8

        # Verify checksum in header (big-endian)
        assert encapsulated[4:6] == b"\xAB\xCD"

    def test_get_protocol_name(self) -> None:
        """Test getting protocol name."""
        gre = GREProtocol(protocol_type="IP")
        assert gre.get_protocol_name() == "IP"

        gre_ipv6 = GREProtocol(protocol_type="IPv6")
        assert gre_ipv6.get_protocol_name() == "IPv6"

    def test_protocol_type_property(self) -> None:
        """Test protocol_type property."""
        gre = GREProtocol(protocol_type="MPLS")
        assert gre.protocol_type == 0x8847

        # Test setter
        gre.protocol_type = "PPP"
        assert gre.protocol_type == 0x880B

    def test_all_protocol_types(self) -> None:
        """Test all supported protocol types."""
        for name, value in GREProtocol.PROTOCOL_TYPES.items():
            gre = GREProtocol(protocol_type=name)
            assert gre.fields["protocol_type"] == value
            assert gre.validate_fields() is True
