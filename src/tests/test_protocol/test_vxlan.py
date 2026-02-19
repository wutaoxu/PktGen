"""Tests for VXLAN protocol implementation using ProtocolFactory."""

import pytest

from src.core.protocol.factory import ProtocolFactory


@pytest.fixture
def factory():
    """Fixture to provide a ProtocolFactory instance."""
    return ProtocolFactory()


class TestVXLANProtocol:
    """Test suite for VXLAN protocol using GenericProtocol."""

    def test_create_vxlan_with_default_values(self, factory) -> None:
        """Test creating VXLAN with default values."""
        vxlan = factory.create_protocol('VXLAN', {})
        assert vxlan.name == "VXLAN"
        # VXLAN should have vni field
        assert 'vni' in vxlan.fields

    def test_create_vxlan_with_custom_vni(self, factory) -> None:
        """Test creating VXLAN with custom VNI."""
        vxlan = factory.create_protocol('VXLAN', {'vni': 12345})
        assert vxlan.fields['vni'] == 12345

    def test_validate_fields(self, factory) -> None:
        """Test validation."""
        vxlan = factory.create_protocol('VXLAN', {})
        assert vxlan.validate_fields() is True

    def test_to_scapy_command(self, factory) -> None:
        """Test Scapy command generation."""
        vxlan = factory.create_protocol('VXLAN', {'vni': 12345})
        cmd = vxlan.to_scapy_command()
        assert "VXLAN" in cmd
        assert "vni=12345" in cmd

    def test_encapsulate(self, factory) -> None:
        """Test VXLAN encapsulation."""
        vxlan = factory.create_protocol('VXLAN', {'vni': 12345})
        inner_data = b"inner packet data"
        result = vxlan.encapsulate(inner_data)

        # Result should be bytes containing the inner data
        assert isinstance(result, bytes)
        assert len(result) >= len(inner_data)
