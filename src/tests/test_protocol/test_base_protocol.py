"""Tests for base protocol class."""

from src.core.protocol.base_protocol import BaseProtocol


class MockProtocol(BaseProtocol):
    """Mock protocol for testing BaseProtocol."""

    def validate_fields(self) -> bool:
        return True

    def to_scapy_command(self) -> str:
        return f"MockProtocol({self.fields})"

    def encapsulate(self, data: bytes) -> bytes:
        return b"MOCK_HEADER" + data


class TestBaseProtocol:
    """Test suite for BaseProtocol class."""

    def test_create_protocol_with_name(self) -> None:
        """Test creating a protocol with name only."""
        protocol = MockProtocol("TestProtocol")
        assert protocol.name == "TestProtocol"
        assert protocol.fields == {}

    def test_create_protocol_with_fields(self) -> None:
        """Test creating a protocol with name and fields."""
        fields = {"field1": "value1", "field2": 123}
        protocol = MockProtocol("TestProtocol", fields)
        assert protocol.name == "TestProtocol"
        assert protocol.fields == fields

    def test_get_fields(self) -> None:
        """Test getting protocol fields."""
        fields = {"src": "192.168.1.1", "dst": "192.168.1.2"}
        protocol = MockProtocol("IP", fields)
        assert protocol.get_fields() == fields

    def test_get_fields_returns_copy(self) -> None:
        """Test that get_fields returns a copy, not reference."""
        fields = {"src": "192.168.1.1"}
        protocol = MockProtocol("IP", fields)
        returned_fields = protocol.get_fields()
        returned_fields["src"] = "10.0.0.1"
        assert protocol.fields["src"] == "192.168.1.1"

    def test_set_field(self) -> None:
        """Test setting a protocol field."""
        protocol = MockProtocol("IP")
        protocol.set_field("src", "10.0.0.1")
        assert protocol.fields["src"] == "10.0.0.1"

    def test_set_field_overwrite(self) -> None:
        """Test overwriting an existing field."""
        protocol = MockProtocol("IP", {"src": "192.168.1.1"})
        protocol.set_field("src", "10.0.0.1")
        assert protocol.fields["src"] == "10.0.0.1"

    def test_mock_protocol_validate(self) -> None:
        """Test mock protocol validation."""
        protocol = MockProtocol("Test")
        assert protocol.validate_fields() is True

    def test_mock_protocol_scapy_command(self) -> None:
        """Test mock protocol scapy command."""
        protocol = MockProtocol("Test", {"key": "value"})
        cmd = protocol.to_scapy_command()
        assert "MockProtocol" in cmd
        assert "key" in cmd

    def test_mock_protocol_encapsulate(self) -> None:
        """Test mock protocol encapsulation."""
        protocol = MockProtocol("Test")
        data = b"test payload"
        result = protocol.encapsulate(data)
        assert result.startswith(b"MOCK_HEADER")
        assert data in result
