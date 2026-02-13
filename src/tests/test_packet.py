"""Tests for PacketBuilder core class."""

import pytest

from src.core.packet import PacketBuilder
from src.core.protocol.base_protocol import BaseProtocol
from src.core.protocol.vxlan import VXLANProtocol


class MockProtocol(BaseProtocol):
    """Mock protocol for testing."""

    def validate_fields(self) -> bool:
        return True

    def to_scapy_command(self) -> str:
        return f"Mock({self.name})"

    def encapsulate(self, data: bytes) -> bytes:
        return f"{self.name}:".encode() + data


class TestPacketBuilder:
    """Test suite for PacketBuilder class."""

    def test_create_empty_packet(self) -> None:
        """Test creating empty packet builder."""
        builder = PacketBuilder()
        assert builder.protocols == []
        assert builder.get_protocol_count() == 0

    def test_add_single_protocol(self) -> None:
        """Test adding a single protocol."""
        builder = PacketBuilder()
        protocol = MockProtocol("Test")
        builder.add_protocol(protocol)

        assert len(builder.protocols) == 1
        assert builder.get_protocol_count() == 1
        assert builder.protocols[0] == protocol

    def test_add_multiple_protocols(self) -> None:
        """Test adding multiple protocols."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Proto1"))
        builder.add_protocol(MockProtocol("Proto2"))
        builder.add_protocol(MockProtocol("Proto3"))

        assert builder.get_protocol_count() == 3

    def test_remove_protocol_by_name(self) -> None:
        """Test removing protocol by name."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Test"))
        builder.remove_protocol("Test")

        assert builder.get_protocol_count() == 0

    def test_remove_protocol_not_found(self) -> None:
        """Test removing non-existent protocol raises error."""
        builder = PacketBuilder()
        with pytest.raises(ValueError, match="Protocol NonExistent not found"):
            builder.remove_protocol("NonExistent")

    def test_build_packet_single_protocol(self) -> None:
        """Test building packet with single protocol."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Test"))
        packet = builder.build_packet()

        assert packet == b"Test:"

    def test_build_packet_multiple_protocols(self) -> None:
        """Test building packet with multiple protocols."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Outer"))
        builder.add_protocol(MockProtocol("Inner"))
        packet = builder.build_packet()

        # Protocols are encapsulated in reverse order
        assert packet == b"Outer:Inner:"

    def test_get_scapy_command_single(self) -> None:
        """Test getting Scapy command with single protocol."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Test"))
        cmd = builder.get_scapy_command()

        assert cmd == "Mock(Test)"

    def test_get_scapy_command_multiple(self) -> None:
        """Test getting Scapy command with multiple protocols."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))
        builder.add_protocol(MockProtocol("IP"))
        cmd = builder.get_scapy_command()

        assert cmd == "Mock(Ether)/Mock(IP)"

    def test_clear_protocols(self) -> None:
        """Test clearing all protocols."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Test1"))
        builder.add_protocol(MockProtocol("Test2"))
        builder.clear()

        assert builder.get_protocol_count() == 0

    def test_get_protocol_names(self) -> None:
        """Test getting list of protocol names."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))
        builder.add_protocol(MockProtocol("IP"))
        builder.add_protocol(MockProtocol("TCP"))

        names = builder.get_protocol_names()
        assert names == ["Ether", "IP", "TCP"]

    def test_get_packet_length(self) -> None:
        """Test getting total packet length."""
        builder = PacketBuilder()
        # Each mock protocol adds "Name:" prefix
        builder.add_protocol(MockProtocol("A"))  # "A:" = 2 bytes
        builder.add_protocol(MockProtocol("BB"))  # "BB:" = 3 bytes

        # Total = "A:BB:" = 5 bytes
        assert builder.get_packet_length() == 5

    def test_build_empty_packet(self) -> None:
        """Test building packet with no protocols."""
        builder = PacketBuilder()
        packet = builder.build_packet()

        assert packet == b""

    def test_add_vxlan_protocol(self) -> None:
        """Test adding VXLAN protocol."""
        builder = PacketBuilder()
        vxlan = VXLANProtocol(vni=12345)
        builder.add_protocol(vxlan)

        assert builder.get_protocol_count() == 1
        assert isinstance(builder.protocols[0], VXLANProtocol)

    def test_build_with_vxlan(self) -> None:
        """Test building packet with VXLAN."""
        builder = PacketBuilder()
        builder.add_protocol(VXLANProtocol(vni=100))
        builder.add_protocol(MockProtocol("Inner"))

        packet = builder.build_packet()
        # VXLAN header (8 bytes) + inner protocol
        assert len(packet) == 8 + 6  # "Inner:" = 6 bytes

    def test_move_protocol_up(self) -> None:
        """Test moving protocol up in the list."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))
        builder.add_protocol(MockProtocol("IP"))
        builder.add_protocol(MockProtocol("TCP"))

        builder.move_protocol("IP", -1)

        names = builder.get_protocol_names()
        assert names == ["IP", "Ether", "TCP"]

    def test_move_protocol_down(self) -> None:
        """Test moving protocol down in the list."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))
        builder.add_protocol(MockProtocol("IP"))
        builder.add_protocol(MockProtocol("TCP"))

        builder.move_protocol("IP", 1)

        names = builder.get_protocol_names()
        assert names == ["Ether", "TCP", "IP"]

    def test_move_protocol_already_at_top(self) -> None:
        """Test moving protocol up when already at top raises error."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))
        builder.add_protocol(MockProtocol("IP"))

        with pytest.raises(ValueError, match="already at the top"):
            builder.move_protocol("Ether", -1)

    def test_move_protocol_already_at_bottom(self) -> None:
        """Test moving protocol down when already at bottom raises error."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))
        builder.add_protocol(MockProtocol("IP"))

        with pytest.raises(ValueError, match="already at the bottom"):
            builder.move_protocol("IP", 1)

    def test_move_protocol_not_found(self) -> None:
        """Test moving non-existent protocol raises error."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))

        with pytest.raises(ValueError, match="Protocol NonExistent not found"):
            builder.move_protocol("NonExistent", -1)
