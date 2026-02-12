"""VXLAN protocol implementation."""

from typing import Any

from src.core.protocol.base_protocol import BaseProtocol


class VXLANProtocol(BaseProtocol):
    """VXLAN (Virtual Extensible LAN) protocol implementation.

        VXLAN is a network virtualization technology that uses a VLAN-like encapsulation
    technique to encapsulate OSI layer 2 Ethernet frames within layer 4 UDP datagrams.

        Attributes:
            DEFAULT_UDP_PORT: Default UDP port for VXLAN (4789).
            VNI_MAX: Maximum valid VNI value (2^24 - 1 = 16777215).

        Protocol Header Format (8 bytes):
            - Flags (1 byte): Always 0x08 (I flag set)
            - Reserved (3 bytes): Reserved for future use
            - VNI (3 bytes): Virtual Network Identifier
            - Reserved (1 byte): Reserved for future use

        Example:
            >>> vxlan = VXLANProtocol(vni=12345)
            >>> vxlan.validate_fields()
            True
            >>> cmd = vxlan.to_scapy_command()
            >>> print(cmd)
            'VXLAN(vni=12345, flags=0x8)'
    """

    DEFAULT_UDP_PORT = 4789
    VNI_MAX = 0xFFFFFF  # 24-bit maximum value

    def __init__(
        self,
        vni: int = 0,
        src_port: int | None = None,
        dst_port: int | None = None,
    ):
        """Initialize VXLAN protocol.

        Args:
            vni: Virtual Network Identifier (0 to 16777215).
            src_port: Source UDP port (default: 4789).
            dst_port: Destination UDP port (default: 4789).
        """
        fields = {
            "vni": vni,
            "src_port": src_port if src_port is not None else self.DEFAULT_UDP_PORT,
            "dst_port": dst_port if dst_port is not None else self.DEFAULT_UDP_PORT,
            "flags": 0x08,  # I flag set
            "reserved": 0,
        }
        super().__init__("VXLAN", fields)

    @property
    def vni(self) -> int:
        """Get VNI value."""
        return int(self.fields["vni"])

    @vni.setter
    def vni(self, value: int) -> None:
        """Set VNI value."""
        self.fields["vni"] = value

    @property
    def src_port(self) -> int:
        """Get source UDP port."""
        return int(self.fields["src_port"])

    @property
    def dst_port(self) -> int:
        """Get destination UDP port."""
        return int(self.fields["dst_port"])

    def validate_fields(self) -> bool:
        """Validate VXLAN fields.

        Returns:
            True if VNI is valid.

        Raises:
            ValueError: If VNI is out of valid range (0-16777215).
        """
        vni = self.fields["vni"]
        if not isinstance(vni, int) or vni < 0 or vni > self.VNI_MAX:
            raise ValueError(f"VNI must be between 0 and {self.VNI_MAX}, got {vni}")
        return True

    def to_scapy_command(self) -> str:
        """Generate Scapy construction command.

        Returns:
            String representing the Scapy command to construct VXLAN header.
        """
        return f"VXLAN(vni={self.fields['vni']}, flags=0x{self.fields['flags']:x})"

    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with VXLAN header.

        Args:
            data: Payload data to encapsulate.

        Returns:
            Bytes containing VXLAN header (8 bytes) + data.

        Note:
            VXLAN header format:
            - Byte 0: Flags (0x08)
            - Bytes 1-3: Reserved (0x00)
            - Bytes 4-6: VNI (big-endian)
            - Byte 7: Reserved (0x00)
        """
        header = self._build_header()
        return header + data

    def _build_header(self) -> bytes:
        """Build VXLAN header bytes.

        Returns:
            8-byte VXLAN header.
        """
        vni = self.fields["vni"]
        return bytes(
            [
                self.fields["flags"],  # Byte 0: Flags
                0x00,  # Byte 1: Reserved
                0x00,  # Byte 2: Reserved
                0x00,  # Byte 3: Reserved
                (vni >> 16) & 0xFF,  # Byte 4: VNI high
                (vni >> 8) & 0xFF,  # Byte 5: VNI mid
                vni & 0xFF,  # Byte 6: VNI low
                0x00,  # Byte 7: Reserved
            ]
        )

    def get_udp_info(self) -> dict[str, Any]:
        """Get UDP port information.

        Returns:
            Dictionary with src_port and dst_port.
        """
        return {
            "src_port": self.fields["src_port"],
            "dst_port": self.fields["dst_port"],
        }
