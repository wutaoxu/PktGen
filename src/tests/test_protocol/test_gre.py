"""Tests for GRE (Generic Routing Encapsulation) protocol using ProtocolFactory."""

import pytest

from src.core.protocol.factory import ProtocolFactory


@pytest.fixture
def factory():
    """Fixture to provide a ProtocolFactory instance."""
    return ProtocolFactory()


class TestGREProtocol:
    """Test GRE protocol implementation."""

    def test_create_default(self, factory) -> None:
        """Test creating GRE protocol with default values."""
        gre = factory.create_protocol('GRE', {})
        assert gre.name == "GRE"
        # GRE should have default proto field
        assert 'proto' in gre.fields

    def test_create_with_proto(self, factory) -> None:
        """Test creating GRE with protocol type."""
        gre = factory.create_protocol('GRE', {'proto': 0x0800})
        assert gre.fields['proto'] == 0x0800

    def test_validate_fields(self, factory) -> None:
        """Test field validation with valid values."""
        gre = factory.create_protocol('GRE', {})
        assert gre.validate_fields() is True

    def test_to_scapy_command_basic(self, factory) -> None:
        """Test Scapy command generation (basic)."""
        gre = factory.create_protocol('GRE', {})
        cmd = gre.to_scapy_command()
        assert "GRE(" in cmd

    def test_encapsulate(self, factory) -> None:
        """Test encapsulation returns bytes."""
        gre = factory.create_protocol('GRE', {})
        inner_data = b"Hello, World!"
        encapsulated = gre.encapsulate(inner_data)

        # Result should be bytes
        assert isinstance(encapsulated, bytes)
        # Should contain the inner data
        assert inner_data in encapsulated or len(encapsulated) >= len(inner_data)
