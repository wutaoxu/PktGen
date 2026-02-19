"""Tests for Ethernet, IP, TCP, UDP protocols using ProtocolFactory."""

import pytest

from src.core.protocol.factory import ProtocolFactory


@pytest.fixture
def factory():
    """Fixture to provide a ProtocolFactory instance."""
    return ProtocolFactory()


class TestEthernetProtocol:
    """Test Ethernet protocol."""

    def test_create_default(self, factory) -> None:
        """Test creating Ethernet with defaults."""
        eth = factory.create_protocol('Ether', {})
        assert eth.name == "Ether"
        # Check that Scapy defaults are present
        assert 'src' in eth.fields
        assert 'dst' in eth.fields

    def test_create_with_custom_fields(self, factory) -> None:
        """Test creating Ethernet with custom fields."""
        eth = factory.create_protocol('Ether', {
            'src': '00:11:22:33:44:55',
            'dst': 'aa:bb:cc:dd:ee:ff'
        })
        assert eth.fields['src'] == '00:11:22:33:44:55'
        assert eth.fields['dst'] == 'aa:bb:cc:dd:ee:ff'

    def test_scapy_command(self, factory) -> None:
        """Test Scapy command generation."""
        eth = factory.create_protocol('Ether', {'src': '00:11:22:33:44:55'})
        cmd = eth.to_scapy_command()
        assert "Ether" in cmd

    def test_validate_fields(self, factory) -> None:
        """Test field validation."""
        eth = factory.create_protocol('Ether', {})
        assert eth.validate_fields() is True


class TestIPProtocol:
    """Test IP protocol."""

    def test_create_default(self, factory) -> None:
        """Test creating IP with defaults."""
        ip = factory.create_protocol('IP', {})
        assert ip.name == "IP"
        assert 'src' in ip.fields
        assert 'dst' in ip.fields

    def test_create_with_custom_fields(self, factory) -> None:
        """Test creating IP with custom fields."""
        ip = factory.create_protocol('IP', {
            'src': '192.168.1.1',
            'dst': '192.168.1.2',
            'ttl': 128
        })
        assert ip.fields['src'] == '192.168.1.1'
        assert ip.fields['dst'] == '192.168.1.2'
        assert ip.fields['ttl'] == 128

    def test_scapy_command(self, factory) -> None:
        """Test Scapy command."""
        ip = factory.create_protocol('IP', {'src': '192.168.1.1', 'dst': '192.168.1.2'})
        cmd = ip.to_scapy_command()
        assert "IP(" in cmd
        assert "192.168.1.1" in cmd

    def test_validate_fields(self, factory) -> None:
        """Test field validation."""
        ip = factory.create_protocol('IP', {})
        assert ip.validate_fields() is True


class TestTCPProtocol:
    """Test TCP protocol."""

    def test_create_default(self, factory) -> None:
        """Test creating TCP with defaults."""
        tcp = factory.create_protocol('TCP', {})
        assert tcp.name == "TCP"
        assert 'sport' in tcp.fields
        assert 'dport' in tcp.fields

    def test_create_with_custom_fields(self, factory) -> None:
        """Test creating TCP with custom fields."""
        tcp = factory.create_protocol('TCP', {'sport': 1234, 'dport': 80})
        assert tcp.fields['sport'] == 1234
        assert tcp.fields['dport'] == 80

    def test_scapy_command(self, factory) -> None:
        """Test Scapy command."""
        tcp = factory.create_protocol('TCP', {'sport': 1234, 'dport': 80})
        cmd = tcp.to_scapy_command()
        assert "TCP(" in cmd
        assert "sport=1234" in cmd

    def test_validate_fields(self, factory) -> None:
        """Test field validation."""
        tcp = factory.create_protocol('TCP', {})
        assert tcp.validate_fields() is True


class TestUDPProtocol:
    """Test UDP protocol."""

    def test_create_default(self, factory) -> None:
        """Test creating UDP with defaults."""
        udp = factory.create_protocol('UDP', {})
        assert udp.name == "UDP"
        assert 'sport' in udp.fields
        assert 'dport' in udp.fields

    def test_create_with_custom_fields(self, factory) -> None:
        """Test creating UDP with custom fields."""
        udp = factory.create_protocol('UDP', {'sport': 53, 'dport': 53})
        assert udp.fields['sport'] == 53
        assert udp.fields['dport'] == 53

    def test_scapy_command(self, factory) -> None:
        """Test Scapy command."""
        udp = factory.create_protocol('UDP', {'sport': 53, 'dport': 53})
        cmd = udp.to_scapy_command()
        assert "UDP(" in cmd

    def test_validate_fields(self, factory) -> None:
        """Test field validation."""
        udp = factory.create_protocol('UDP', {})
        assert udp.validate_fields() is True
