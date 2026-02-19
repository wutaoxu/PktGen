"""Tests for PacketBuilder core class using ProtocolFactory."""

import pytest

from src.core.packet import PacketBuilder
from src.core.protocol.base_protocol import BaseProtocol
from src.core.protocol.factory import ProtocolFactory


class MockProtocol(BaseProtocol):
    """Mock protocol for testing."""

    def validate_fields(self) -> bool:
        return True

    def to_scapy_command(self) -> str:
        return f"Mock({self.name})"

    def encapsulate(self, data: bytes) -> bytes:
        return f"{self.name}:".encode() + data


@pytest.fixture
def factory():
    """Fixture to provide a ProtocolFactory instance."""
    return ProtocolFactory()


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

    def test_build_packet_empty(self) -> None:
        """Test building empty packet returns empty bytes."""
        builder = PacketBuilder()
        assert builder.build_packet() == b""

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

    def test_get_scapy_command_empty(self) -> None:
        """Test getting Scapy command with no protocols."""
        builder = PacketBuilder()
        assert builder.get_scapy_command() == ""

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

    def test_get_protocol_names_empty(self) -> None:
        """Test getting protocol names with empty builder."""
        builder = PacketBuilder()
        assert builder.get_protocol_names() == []

    def test_get_packet_length(self) -> None:
        """Test getting total packet length."""
        builder = PacketBuilder()
        # Each mock protocol adds "Name:" prefix
        builder.add_protocol(MockProtocol("A"))  # "A:" = 2 bytes
        builder.add_protocol(MockProtocol("BB"))  # "BB:" = 3 bytes

        # Total = "A:BB:" = 5 bytes
        assert builder.get_packet_length() == 5

    def test_get_packet_length_empty(self) -> None:
        """Test getting packet length with empty builder."""
        builder = PacketBuilder()
        assert builder.get_packet_length() == 0

    def test_build_empty_packet(self) -> None:
        """Test building packet with no protocols."""
        builder = PacketBuilder()
        packet = builder.build_packet()

        assert packet == b""

    def test_add_vxlan_protocol(self, factory) -> None:
        """Test adding VXLAN protocol."""
        builder = PacketBuilder()
        vxlan = factory.create_protocol('VXLAN', {'vni': 12345})
        builder.add_protocol(vxlan)

        assert builder.get_protocol_count() == 1
        assert builder.protocols[0].name == 'VXLAN'

    def test_build_with_vxlan(self, factory) -> None:
        """Test building packet with VXLAN."""
        builder = PacketBuilder()
        vxlan = factory.create_protocol('VXLAN', {'vni': 100})
        builder.add_protocol(vxlan)
        builder.add_protocol(MockProtocol("Inner"))

        packet = builder.build_packet()
        # VXLAN header (8 bytes) + inner protocol
        assert len(packet) == 8 + 6  # "Inner:" = 6 bytes

    def test_build_with_real_protocols(self, factory) -> None:
        """Test building packet with real protocol implementations."""
        builder = PacketBuilder()
        builder.add_protocol(factory.create_protocol('Ether', {}))
        builder.add_protocol(factory.create_protocol('IP', {}))
        builder.add_protocol(factory.create_protocol('UDP', {}))

        packet = builder.build_packet()
        # Ethernet (14) + IP (20) + UDP (8) = 42 bytes
        assert len(packet) == 42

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

    def test_remove_protocol_by_index(self) -> None:
        """Test removing protocol by index."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))
        builder.add_protocol(MockProtocol("IP"))
        builder.add_protocol(MockProtocol("TCP"))

        builder.remove_protocol_by_index(1)  # Remove IP

        assert builder.get_protocol_count() == 2
        assert builder.get_protocol_names() == ["Ether", "TCP"]

    def test_remove_protocol_by_index_first(self) -> None:
        """Test removing first protocol by index."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))
        builder.add_protocol(MockProtocol("IP"))

        builder.remove_protocol_by_index(0)

        assert builder.get_protocol_names() == ["IP"]

    def test_remove_protocol_by_index_last(self) -> None:
        """Test removing last protocol by index."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))
        builder.add_protocol(MockProtocol("IP"))

        builder.remove_protocol_by_index(1)

        assert builder.get_protocol_names() == ["Ether"]

    def test_remove_protocol_by_index_invalid(self) -> None:
        """Test removing protocol by invalid index raises error."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))

        with pytest.raises(ValueError, match="out of range"):
            builder.remove_protocol_by_index(5)

    def test_remove_protocol_by_index_negative(self) -> None:
        """Test removing protocol by negative index raises error."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))

        with pytest.raises(ValueError, match="out of range"):
            builder.remove_protocol_by_index(-1)

    def test_remove_protocol_by_index_empty(self) -> None:
        """Test removing protocol from empty builder raises error."""
        builder = PacketBuilder()

        with pytest.raises(ValueError, match="out of range"):
            builder.remove_protocol_by_index(0)

    def test_move_protocol_by_index_up(self) -> None:
        """Test moving protocol by index up."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))
        builder.add_protocol(MockProtocol("IP"))
        builder.add_protocol(MockProtocol("TCP"))

        builder.move_protocol_by_index(1, -1)  # Move IP up

        assert builder.get_protocol_names() == ["IP", "Ether", "TCP"]

    def test_move_protocol_by_index_down(self) -> None:
        """Test moving protocol by index down."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))
        builder.add_protocol(MockProtocol("IP"))
        builder.add_protocol(MockProtocol("TCP"))

        builder.move_protocol_by_index(1, 1)  # Move IP down

        assert builder.get_protocol_names() == ["Ether", "TCP", "IP"]

    def test_move_protocol_by_index_to_top(self) -> None:
        """Test moving protocol by index to top raises error."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))
        builder.add_protocol(MockProtocol("IP"))

        with pytest.raises(ValueError, match="Already at the top"):
            builder.move_protocol_by_index(0, -1)

    def test_move_protocol_by_index_to_bottom(self) -> None:
        """Test moving protocol by index to bottom raises error."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))
        builder.add_protocol(MockProtocol("IP"))

        with pytest.raises(ValueError, match="Already at the bottom"):
            builder.move_protocol_by_index(1, 1)

    def test_move_protocol_by_index_out_of_range(self) -> None:
        """Test moving protocol by out of range index raises error."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))

        with pytest.raises(ValueError, match="out of range"):
            builder.move_protocol_by_index(5, 1)

    def test_move_protocol_by_index_negative(self) -> None:
        """Test moving protocol by negative index raises error."""
        builder = PacketBuilder()
        builder.add_protocol(MockProtocol("Ether"))

        with pytest.raises(ValueError, match="out of range"):
            builder.move_protocol_by_index(-1, 1)

    def test_move_protocol_by_index_empty(self) -> None:
        """Test moving protocol in empty builder raises error."""
        builder = PacketBuilder()

        with pytest.raises(ValueError, match="out of range"):
            builder.move_protocol_by_index(0, 1)

    def test_complete_workflow(self, factory) -> None:
        """Test complete packet building workflow."""
        builder = PacketBuilder()

        # Add protocols using factory
        builder.add_protocol(factory.create_protocol('Ether', {}))
        builder.add_protocol(factory.create_protocol('IP', {'src': '192.168.1.1', 'dst': '192.168.1.2'}))
        builder.add_protocol(factory.create_protocol('TCP', {'sport': 12345, 'dport': 80}))

        # Verify initial state
        assert builder.get_protocol_count() == 3
        assert len(builder.get_protocol_names()) == 3

        # Build packet
        packet = builder.build_packet()
        assert len(packet) > 0
        assert builder.get_packet_length() == len(packet)

        # Get Scapy command
        cmd = builder.get_scapy_command()
        assert "Ether(" in cmd
        assert "IP(" in cmd
        assert "TCP(" in cmd

        # Move protocol
        builder.move_protocol("IP", -1)
        assert builder.get_protocol_names()[0] == "IP"

        # Remove protocol
        builder.remove_protocol("TCP")
        assert builder.get_protocol_count() == 2

        # Clear
        builder.clear()
        assert builder.get_protocol_count() == 0
        assert builder.build_packet() == b""
