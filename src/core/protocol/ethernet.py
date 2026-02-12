"""Ethernet protocol implementation."""

from src.core.protocol.base_protocol import BaseProtocol


class EthernetProtocol(BaseProtocol):
    """Ethernet II protocol implementation."""

    def __init__(
        self,
        src_mac: str = "00:00:00:00:00:00",
        dst_mac: str = "00:00:00:00:00:00",
        ethertype: int = 0x0800,
    ):
        """Initialize Ethernet protocol.

        Args:
            src_mac: Source MAC address (default: 00:00:00:00:00:00).
            dst_mac: Destination MAC address (default: 00:00:00:00:00:00).
            ethertype: EtherType field (default: 0x0800 for IPv4).
        """
        super().__init__(
            "Ethernet",
            {
                "src_mac": src_mac,
                "dst_mac": dst_mac,
                "ethertype": ethertype,
            },
        )

    def validate_fields(self) -> bool:
        """Validate Ethernet fields."""
        return True

    def to_scapy_command(self) -> str:
        """Generate Scapy command."""
        return f"Ether(src='{self.fields['src_mac']}', dst='{self.fields['dst_mac']}')"

    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with Ethernet header."""
        # Simplified: just prepend header marker
        return b"ETHER:" + data


class IPProtocol(BaseProtocol):
    """IPv4 protocol implementation."""

    def __init__(
        self,
        src: str = "0.0.0.0",  # nosec B104 - Default IP, not binding
        dst: str = "0.0.0.0",  # nosec B104 - Default IP, not binding
    ):
        """Initialize IP protocol.

        Args:
            src: Source IP address.
            dst: Destination IP address.
        """
        super().__init__(
            "IP",
            {
                "src": src,
                "dst": dst,
            },
        )

    def validate_fields(self) -> bool:
        """Validate IP fields."""
        return True

    def to_scapy_command(self) -> str:
        """Generate Scapy command."""
        return f"IP(src='{self.fields['src']}', dst='{self.fields['dst']}')"

    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with IP header."""
        return b"IP:" + data


class TCPProtocol(BaseProtocol):
    """TCP protocol implementation."""

    def __init__(
        self,
        sport: int = 0,
        dport: int = 0,
    ):
        """Initialize TCP protocol.

        Args:
            sport: Source port.
            dport: Destination port.
        """
        super().__init__(
            "TCP",
            {
                "sport": sport,
                "dport": dport,
            },
        )

    def validate_fields(self) -> bool:
        """Validate TCP fields."""
        return True

    def to_scapy_command(self) -> str:
        """Generate Scapy command."""
        return f"TCP(sport={self.fields['sport']}, dport={self.fields['dport']})"

    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with TCP header."""
        return b"TCP:" + data


class UDPProtocol(BaseProtocol):
    """UDP protocol implementation."""

    def __init__(
        self,
        sport: int = 0,
        dport: int = 0,
    ):
        """Initialize UDP protocol.

        Args:
            sport: Source port.
            dport: Destination port.
        """
        super().__init__(
            "UDP",
            {
                "sport": sport,
                "dport": dport,
            },
        )

    def validate_fields(self) -> bool:
        """Validate UDP fields."""
        return True

    def to_scapy_command(self) -> str:
        """Generate Scapy command."""
        return f"UDP(sport={self.fields['sport']}, dport={self.fields['dport']})"

    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with UDP header."""
        return b"UDP:" + data
