"""IP-in-IP (IP Encapsulation) protocol implementation."""

from src.core.protocol.base_protocol import BaseProtocol


class IPinIPProtocol(BaseProtocol):
    """IP-in-IP (IP Encapsulation) protocol implementation.

    IP-in-IP is a tunneling protocol that encapsulates IP datagrams within IP datagrams.
    It is defined in RFC 2003 and is one of the simplest tunneling mechanisms.

    Protocol Characteristics:
        - Protocol Number: 4 (in outer IP header)
        - No additional header: The encapsulated IP packet follows immediately
        - TTL handling: Inner TTL is typically decremented by 1
        - Minimal overhead: No additional tunnel headers

    Example:
        >>> ipip = IPinIPProtocol()
        >>> ipip.validate_fields()
        True
        >>> cmd = ipip.to_scapy_command()
        >>> print(cmd)
        'IP()'

    Note:
        Unlike other tunnel protocols (VXLAN, GRE), IP-in-IP does not add
        a separate tunnel header. Instead, it simply wraps the inner IP
        packet in an outer IP packet with protocol number 4.
    """

    IP_PROTOCOL_NUMBER = 4  # IP-in-IP protocol number

    def __init__(self, inner_protocol: str = "IP"):
        """Initialize IP-in-IP protocol.

        Args:
            inner_protocol: Type of inner protocol (default: 'IP').
                Currently supported: 'IP', 'IPv6'
        """
        fields = {
            "protocol": self.IP_PROTOCOL_NUMBER,
            "inner_protocol": inner_protocol,
        }
        super().__init__("IP-in-IP", fields)

    @property
    def protocol_number(self) -> int:
        """Get IP protocol number for IP-in-IP."""
        return self.IP_PROTOCOL_NUMBER

    @property
    def inner_protocol(self) -> str:
        """Get inner protocol type."""
        return str(self.fields.get("inner_protocol", "IP"))

    def validate_fields(self) -> bool:
        """Validate IP-in-IP fields.

        Returns:
            True if protocol is valid.

        Raises:
            ValueError: If inner protocol is not supported.
        """
        protocol = self.fields.get("protocol")
        if protocol != self.IP_PROTOCOL_NUMBER:
            raise ValueError(
                f"IP-in-IP protocol number must be {self.IP_PROTOCOL_NUMBER}, got {protocol}"
            )

        inner = self.fields.get("inner_protocol", "IP")
        supported = ["IP", "IPv6"]
        if inner not in supported:
            raise ValueError(
                f"Unsupported inner protocol: {inner}. " f"Must be one of: {supported}"
            )

        return True

    def to_scapy_command(self) -> str:
        """Generate Scapy construction command.

        Returns:
            String representing the Scapy command.
            For IP-in-IP, this is simply the outer IP() since the
            protocol field will be set appropriately.
        """
        return "IP(proto=4)"

    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with IP-in-IP.

        For IP-in-IP, there is no additional header. The data (which should
        be a complete IP packet) is simply passed through. The actual
        encapsulation is handled by the outer IP layer setting protocol=4.

        Args:
            data: Inner IP packet data to encapsulate.

        Returns:
            Bytes containing the inner IP packet (no additional header).

        Note:
            Unlike VXLAN or GRE which add tunnel headers, IP-in-IP relies
            on the outer IP header's protocol field (set to 4) to indicate
            encapsulation. This method simply returns the data unchanged.
        """
        # IP-in-IP doesn't add any headers
        # The encapsulation is indicated by outer IP protocol field = 4
        return data

    def get_tunnel_info(self) -> dict[str, str | int]:
        """Get tunnel information.

        Returns:
            Dictionary with tunnel details.
        """
        return {
            "type": "IP-in-IP",
            "protocol_number": self.IP_PROTOCOL_NUMBER,
            "inner_protocol": self.fields.get("inner_protocol", "IP"),
            "has_tunnel_header": False,  # IP-in-IP has no extra header
        }

    @classmethod
    def is_valid_inner_packet(cls, packet: bytes) -> bool:
        """Check if bytes represent a valid inner IP packet.

        Args:
            packet: Packet bytes to validate.

        Returns:
            True if packet starts with valid IP version (4 or 6).
        """
        if len(packet) < 1:
            return False

        # Check IP version (first 4 bits)
        version = (packet[0] >> 4) & 0x0F
        return version in [4, 6]
