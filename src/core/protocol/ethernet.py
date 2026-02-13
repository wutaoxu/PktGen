"""Ethernet protocol implementation."""

import struct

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

    def _mac_to_bytes(self, mac: str) -> bytes:
        """Convert MAC address string to bytes."""
        return bytes(int(x, 16) for x in mac.split(":"))

    def validate_fields(self) -> bool:
        """Validate Ethernet fields."""
        return True

    def to_scapy_command(self) -> str:
        """Generate Scapy command."""
        return f"Ether(src='{self.fields['src_mac']}', dst='{self.fields['dst_mac']}')"

    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with Ethernet header.

        Ethernet header format (14 bytes):
        - Destination MAC: 6 bytes
        - Source MAC: 6 bytes
        - EtherType: 2 bytes
        """
        dst_mac = self._mac_to_bytes(self.fields["dst_mac"])
        src_mac = self._mac_to_bytes(self.fields["src_mac"])
        ethertype = struct.pack(">H", self.fields["ethertype"])

        header = dst_mac + src_mac + ethertype
        return header + data


class IPProtocol(BaseProtocol):
    """IPv4 protocol implementation."""

    def __init__(
        self,
        src: str = "0.0.0.0",  # nosec B104 - Default IP, not binding
        dst: str = "0.0.0.0",  # nosec B104 - Default IP, not binding
        ttl: int = 64,
    ):
        """Initialize IP protocol.

        Args:
            src: Source IP address.
            dst: Destination IP address.
            ttl: Time to live.
        """
        super().__init__(
            "IP",
            {
                "src": src,
                "dst": dst,
                "ttl": ttl,
            },
        )

    def _ip_to_bytes(self, ip: str) -> bytes:
        """Convert IP address string to bytes."""
        return bytes(int(x) for x in ip.split("."))

    def validate_fields(self) -> bool:
        """Validate IP fields."""
        return True

    def to_scapy_command(self) -> str:
        """Generate Scapy command."""
        return f"IP(src='{self.fields['src']}', dst='{self.fields['dst']}')"

    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with IP header.

        IP header format (minimum 20 bytes):
        - Version/IHL: 1 byte
        - TOS: 1 byte
        - Total Length: 2 bytes
        - Identification: 2 bytes
        - Flags/Fragment Offset: 2 bytes
        - TTL: 1 byte
        - Protocol: 1 byte (TCP=6, UDP=17)
        - Header Checksum: 2 bytes
        - Source IP: 4 bytes
        - Destination IP: 4 bytes
        """
        version_ihl = 0x45  # Version 4, IHL 5 (20 bytes)
        tos = 0
        total_length = 20 + len(data)
        identification = 0
        flags_offset = 0x4000  # Don't fragment
        ttl = self.fields["ttl"]
        protocol = 6 if data.startswith(b"\x00\x00") else 17  # TCP or UDP
        checksum = 0  # Simplified, no checksum calculation

        src_ip = self._ip_to_bytes(self.fields["src"])
        dst_ip = self._ip_to_bytes(self.fields["dst"])

        header = struct.pack(
            ">BBHHHBBH",
            version_ihl,
            tos,
            total_length,
            identification,
            flags_offset,
            ttl,
            protocol,
            checksum,
        )
        header += src_ip + dst_ip

        return header + data


class TCPProtocol(BaseProtocol):
    """TCP protocol implementation."""

    def __init__(
        self,
        sport: int = 0,
        dport: int = 0,
        seq: int = 0,
        ack: int = 0,
    ):
        """Initialize TCP protocol.

        Args:
            sport: Source port.
            dport: Destination port.
            seq: Sequence number.
            ack: Acknowledgment number.
        """
        super().__init__(
            "TCP",
            {
                "sport": sport,
                "dport": dport,
                "seq": seq,
                "ack": ack,
            },
        )

    def validate_fields(self) -> bool:
        """Validate TCP fields."""
        return True

    def to_scapy_command(self) -> str:
        """Generate Scapy command."""
        return f"TCP(sport={self.fields['sport']}, dport={self.fields['dport']})"

    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with TCP header.

        TCP header format (minimum 20 bytes):
        - Source Port: 2 bytes
        - Destination Port: 2 bytes
        - Sequence Number: 4 bytes
        - Acknowledgment Number: 4 bytes
        - Data Offset/Reserved/Flags: 2 bytes
        - Window Size: 2 bytes
        - Checksum: 2 bytes
        - Urgent Pointer: 2 bytes
        """
        sport = self.fields["sport"]
        dport = self.fields["dport"]
        seq = self.fields["seq"]
        ack = self.fields["ack"]
        data_offset_flags = 0x5018  # 5 (20 bytes header) + PSH + ACK flags
        window = 65535
        checksum = 0
        urgent = 0

        header = struct.pack(
            ">HHIIHHHH", sport, dport, seq, ack, data_offset_flags, window, checksum, urgent
        )

        return header + data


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
        """Encapsulate data with UDP header.

        UDP header format (8 bytes):
        - Source Port: 2 bytes
        - Destination Port: 2 bytes
        - Length: 2 bytes
        - Checksum: 2 bytes
        """
        sport = self.fields["sport"]
        dport = self.fields["dport"]
        length = 8 + len(data)
        checksum = 0

        header = struct.pack(">HHHH", sport, dport, length, checksum)

        return header + data
