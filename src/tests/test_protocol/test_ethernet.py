"""Tests for Ethernet, IP, TCP, UDP protocols."""

from src.core.protocol.ethernet import (
    EthernetProtocol,
    IPProtocol,
    TCPProtocol,
    UDPProtocol,
)


class TestEthernetProtocol:
    """Test Ethernet protocol."""

    def test_create_default(self) -> None:
        """Test creating Ethernet with defaults."""
        eth = EthernetProtocol()
        assert eth.name == "Ethernet"
        assert eth.fields["src"] == "00:11:22:33:44:55"
        assert eth.fields["dst"] == "ff:ff:ff:ff:ff:ff"

    def test_scapy_command(self) -> None:
        """Test Scapy command generation."""
        eth = EthernetProtocol(src="00:11:22:33:44:55")
        cmd = eth.to_scapy_command()
        assert "Ether" in cmd
        assert "00:11:22:33:44:55" in cmd

    def test_encapsulate(self) -> None:
        """Test encapsulation returns correct binary format."""
        eth = EthernetProtocol()
        result = eth.encapsulate(b"data")
        # Ethernet header is 14 bytes (6 dst MAC + 6 src MAC + 2 ethertype)
        assert len(result) == 14 + 4  # header + "data"
        # Check ethertype (bytes 12-13) - default is 0x0800 (2048, IPv4)
        assert result[12:14] == b"\x08\x00"


class TestIPProtocol:
    """Test IP protocol."""

    def test_create_default(self) -> None:
        """Test creating IP with defaults."""
        ip = IPProtocol()
        assert ip.name == "IP"
        assert ip.fields["src"] == "192.168.1.100"  # nosec B104 - 测试默认值

    def test_scapy_command(self) -> None:
        """Test Scapy command."""
        ip = IPProtocol(src="192.168.1.1", dst="192.168.1.2")
        cmd = ip.to_scapy_command()
        assert "IP(" in cmd
        assert "192.168.1.1" in cmd


class TestTCPProtocol:
    """Test TCP protocol."""

    def test_create_default(self) -> None:
        """Test creating TCP with defaults."""
        tcp = TCPProtocol()
        assert tcp.name == "TCP"
        assert tcp.fields["sport"] == 0

    def test_scapy_command(self) -> None:
        """Test Scapy command."""
        tcp = TCPProtocol(sport=1234, dport=80)
        cmd = tcp.to_scapy_command()
        assert "TCP(" in cmd
        assert "sport=1234" in cmd


class TestUDPProtocol:
    """Test UDP protocol."""

    def test_create_default(self) -> None:
        """Test creating UDP with defaults."""
        udp = UDPProtocol()
        assert udp.name == "UDP"

    def test_scapy_command(self) -> None:
        """Test Scapy command."""
        udp = UDPProtocol(sport=53, dport=53)
        cmd = udp.to_scapy_command()
        assert "UDP(" in cmd
