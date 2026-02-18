"""GRE (Generic Routing Encapsulation) protocol implementation."""

import struct
from typing import Optional

from src.core.protocol.base_protocol import BaseProtocol


class GREProtocol(BaseProtocol):
    """GRE (Generic Routing Encapsulation) protocol implementation.

    GRE is a tunneling protocol developed by Cisco that can encapsulate a wide
    variety of network layer protocols inside virtual point-to-point links.

    Protocol Header Format (4-16 bytes):
        - Flags (2 bits): Checksum present, Key present
        - Version (3 bits): Always 0
        - Protocol Type (2 bytes): EtherType of encapsulated protocol
        - Checksum (2 bytes, optional): GRE header checksum
        - Key (4 bytes, optional): Tunnel key for multiplexing
        - Sequence Number (4 bytes, optional): Sequence number for reordering

    Attributes:
        PROTOCOL_TYPES: Mapping of protocol names to EtherType values.

    Example:
        >>> gre = GREProtocol(protocol_type='IP')
        >>> gre.validate_fields()
        True
        >>> cmd = gre.to_scapy_command()
        >>> print(cmd)
        'GRE(proto=0x800)'
    """

    # EtherType values for common protocols
    PROTOCOL_TYPES = {
        "IP": 0x0800,  # IPv4
        "IPv6": 0x86DD,  # IPv6
        "PPP": 0x880B,  # Point-to-Point Protocol
        "MPLS": 0x8847,  # MPLS Unicast
        "MPLS_MULTI": 0x8848,  # MPLS Multicast
    }

    def __init__(
        self,
        protocol_type: str = "IP",
        checksum: Optional[int] = None,
        key: Optional[int] = None,
        sequence: Optional[int] = None,
    ):
        """Initialize GRE protocol.

        Args:
            protocol_type: Protocol type name (default: 'IP').
                Available: 'IP', 'IPv6', 'PPP', 'MPLS', 'MPLS_MULTI'
            checksum: Optional checksum value.
            key: Optional tunnel key for multiplexing.
            sequence: Optional sequence number.
        """
        fields: dict[str, int] = {
            "flags": self._calculate_flags(checksum, key, sequence),
            "version": 0,
            "protocol_type": self.PROTOCOL_TYPES.get(protocol_type, 0x0800),
        }

        if checksum is not None:
            fields["checksum"] = checksum
        if key is not None:
            fields["key"] = key
        if sequence is not None:
            fields["sequence"] = sequence

        super().__init__("GRE", fields)
        self._inner_protocol = protocol_type

    def _calculate_flags(
        self,
        checksum: Optional[int],
        key: Optional[int],
        sequence: Optional[int],
    ) -> int:
        """Calculate GRE flags byte.

        Args:
            checksum: Checksum value (enables checksum bit if present).
            key: Key value (enables key bit if present).
            sequence: Sequence value (enables sequence bit if present).

        Returns:
            Flags byte value.
        """
        flags = 0
        if checksum is not None:
            flags |= 0x8000  # Checksum Present
        if key is not None:
            flags |= 0x2000  # Key Present
        if sequence is not None:
            flags |= 0x1000  # Sequence Number Present
        return flags

    @property
    def protocol_type(self) -> int:
        """Get protocol type EtherType value."""
        return int(self.fields["protocol_type"])

    @protocol_type.setter
    def protocol_type(self, value: str) -> None:
        """Set protocol type by name."""
        self.fields["protocol_type"] = self.PROTOCOL_TYPES.get(value, 0x0800)
        self._inner_protocol = value

    def validate_fields(self) -> bool:
        """Validate GRE fields.

        Returns:
            True if all fields are valid.

        Raises:
            ValueError: If protocol type is invalid.
        """
        protocol_type = self.fields.get("protocol_type")
        if protocol_type not in self.PROTOCOL_TYPES.values():
            raise ValueError(
                f"Invalid protocol type: {protocol_type}. "
                f"Must be one of: {list(self.PROTOCOL_TYPES.keys())}"
            )

        # Validate key range if present
        if "key" in self.fields:
            key = self.fields["key"]
            if not isinstance(key, int) or key < 0 or key > 0xFFFFFFFF:
                raise ValueError(f"Key must be 32-bit unsigned integer, got {key}")

        return True

    def to_scapy_command(self) -> str:
        """Generate Scapy construction command.

        Returns:
            String representing the Scapy command to construct GRE header.
        """
        params = [f"proto=0x{self.fields['protocol_type']:x}"]

        if "key" in self.fields:
            params.append(f"key={self.fields['key']}")
        if "sequence" in self.fields:
            params.append(f"seqence_number={self.fields['sequence']}")

        return f"GRE({', '.join(params)})"

    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with GRE header.

        Args:
            data: Payload data to encapsulate.

        Returns:
            Bytes containing GRE header + data.
        """
        header = self._build_header()
        return header + data

    def _build_header(self) -> bytes:
        """Build GRE header bytes.

        Returns:
            Variable-length GRE header (minimum 4 bytes).
        """
        # Build base header (4 bytes minimum)
        flags = self.fields["flags"]
        version = self.fields["version"]
        protocol_type = self.fields["protocol_type"]

        header = struct.pack(">HH", flags | version, protocol_type)

        # Add optional fields
        if "checksum" in self.fields:
            checksum = self.fields["checksum"]
            header += struct.pack(">H", checksum)
            # Reserved field (2 bytes) when checksum is present
            header += b"\x00\x00"

        if "key" in self.fields:
            key = self.fields["key"]
            header += struct.pack(">I", key)

        if "sequence" in self.fields:
            sequence = self.fields["sequence"]
            header += struct.pack(">I", sequence)

        return header

    def get_protocol_name(self) -> str:
        """Get human-readable protocol type name.

        Returns:
            Protocol type name.
        """
        protocol_type = self.fields["protocol_type"]
        for name, value in self.PROTOCOL_TYPES.items():
            if value == protocol_type:
                return name
        return f"Unknown(0x{protocol_type:04x})"
