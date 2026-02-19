"""Tests for IP-in-IP (IP Encapsulation) protocol using ProtocolFactory."""

import pytest

from src.core.protocol.factory import ProtocolFactory


@pytest.fixture
def factory():
    """Fixture to provide a ProtocolFactory instance."""
    return ProtocolFactory()


class TestIPinIPProtocol:
    """Test IP-in-IP protocol implementation using GenericProtocol."""

    def test_create_default(self, factory) -> None:
        """Test creating IP-in-IP protocol with default values."""
        # IP-in-IP is represented as IP with proto=4
        ipip = factory.create_protocol('IP', {'proto': 4})
        assert ipip.name == "IP"
        assert ipip.fields['proto'] == 4

    def test_validate_fields(self, factory) -> None:
        """Test field validation with valid values."""
        ipip = factory.create_protocol('IP', {'proto': 4})
        assert ipip.validate_fields() is True

    def test_to_scapy_command(self, factory) -> None:
        """Test Scapy command generation."""
        ipip = factory.create_protocol('IP', {'proto': 4})
        cmd = ipip.to_scapy_command()
        assert "IP(" in cmd
        assert "proto=4" in cmd

    def test_encapsulate(self, factory) -> None:
        """Test encapsulation."""
        ipip = factory.create_protocol('IP', {'proto': 4})
        inner_data = b"Inner IP packet"
        encapsulated = ipip.encapsulate(inner_data)

        # Should return bytes
        assert isinstance(encapsulated, bytes)
