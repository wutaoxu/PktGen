"""Ethernet protocol implementation."""

import struct

from src.core.protocol.base_protocol import BaseProtocol


# Scapy default values for comparison
def get_scapy_defaults(protocol_name: str) -> dict:
    """Get Scapy default values for a protocol."""
    try:
        from scapy.all import Ether, IP, TCP, UDP
        if protocol_name == "Ethernet":
            return {f.name: f.default for f in Ether.fields_desc}
        elif protocol_name == "IP":
            return {f.name: f.default for f in IP.fields_desc}
        elif protocol_name == "TCP":
            return {f.name: f.default for f in TCP.fields_desc}
        elif protocol_name == "UDP":
            return {f.name: f.default for f in UDP.fields_desc}
    except ImportError:
        pass
    return {}


class EthernetProtocol(BaseProtocol):
    """Ethernet II protocol implementation."""

    def __init__(
        self,
        src: str = "00:11:22:33:44:55",
        dst: str = "ff:ff:ff:ff:ff:ff",
        type: int = 0x0800,
    ):
        """Initialize Ethernet protocol.

        Args:
            src: Source MAC address.
            dst: Destination MAC address.
            type: EtherType field (default: 0x0800 for IPv4).
        """
        super().__init__(
            "Ethernet",
            {
                "src": src,
                "dst": dst,
                "type": type,
            },
        )

    def _mac_to_bytes(self, mac: str) -> bytes:
        """Convert MAC address string to bytes."""
        return bytes(int(x, 16) for x in mac.split(":"))

    def validate_fields(self) -> bool:
        """Validate Ethernet fields."""
        return True

    def to_scapy_command(self) -> str:
        """Generate Scapy command with all explicitly set fields."""
        params = []
        
        for field_name, value in self.fields.items():
            if field_name == "type":
                # Handle type specially - it's an int but displayed as string in Scapy
                params.append(f"{field_name}={value}")
            else:
                params.append(f"{field_name}='{value}'")
        
        if params:
            return f"Ether({', '.join(params)})"
        return "Ether()"

    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with Ethernet header.

        Ethernet header format (14 bytes):
        - Destination MAC: 6 bytes
        - Source MAC: 6 bytes
        - EtherType: 2 bytes
        """
        dst_mac = self._mac_to_bytes(self.fields["dst"])
        src_mac = self._mac_to_bytes(self.fields["src"])
        ethertype_val = self.fields["type"]
        if isinstance(ethertype_val, str):
            ethertype_val = int(ethertype_val, 0)
        ethertype = struct.pack(">H", ethertype_val)

        header = dst_mac + src_mac + ethertype
        return header + data


class IPProtocol(BaseProtocol):
    """IPv4 protocol implementation."""

    DEFAULTS = {
        "src": "192.168.1.100",
        "dst": "192.168.1.1", 
        "ttl": 64,
        "chksum": None,
    }

    def __init__(
        self,
        src: str = "192.168.1.100",
        dst: str = "192.168.1.1",
        ttl: int = 64,
        chksum: int | None = None,
        **kwargs,  # Accept extra fields from GUI
    ):
        """Initialize IP protocol.

        Args:
            src: Source IP address.
            dst: Destination IP address.
            ttl: Time to live.
            chksum: Checksum value (optional, auto-calculated if None).
            **kwargs: Extra fields from GUI (ignored).
        """
        fields = {
            "src": src,
            "dst": dst,
            "ttl": ttl,
        }
        if chksum is not None and chksum != "":
            fields["chksum"] = chksum
        super().__init__("IP", fields)

    def _ip_to_bytes(self, ip: str) -> bytes:
        """Convert IP address string to bytes."""
        return bytes(int(x) for x in ip.split("."))

    def validate_fields(self) -> bool:
        """Validate IP fields."""
        return True

    def to_scapy_command(self) -> str:
        """Generate Scapy command with only modified fields (compared to Scapy defaults)."""
        scapy_defaults = get_scapy_defaults("IP")
        params = []
        
        for field_name, value in self.fields.items():
            scapy_default = scapy_defaults.get(field_name)
            
            # Special handling for chksum - always include if explicitly set
            if field_name == "chksum":
                if value is not None and str(value) != "":
                    params.append(f"chksum={value}")
                continue
            
            # Compare with Scapy defaults
            if scapy_default is not None:
                if isinstance(scapy_default, str):
                    is_different = str(value) != str(scapy_default)
                elif isinstance(scapy_default, int):
                    try:
                        is_different = int(value) != scapy_default
                    except (ValueError, TypeError):
                        is_different = True
                else:
                    is_different = str(value) != str(scapy_default)
            else:
                # Scapy default is None (e.g., src, dst are None by default)
                # Include if value is meaningful
                is_different = bool(value) and str(value) not in ["0.0.0.0", ""]
            
            if is_different:
                if field_name in ["src", "dst"]:
                    params.append(f"{field_name}='{value}'")
                else:
                    params.append(f"{field_name}={value}")
        
        if params:
            return f"IP({', '.join(params)})"
        return "IP()"

    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with IP header."""
        version_ihl = 0x45
        tos = 0
        total_length = 20 + len(data)
        identification = 0
        flags_offset = 0x4000
        ttl = int(self.fields["ttl"])
        protocol = 6 if data.startswith(b"\x00\x00") else 17
        
        # Use custom checksum if provided
        if "chksum" in self.fields:
            checksum_val = self.fields["chksum"]
            if isinstance(checksum_val, str):
                checksum = int(checksum_val, 0) if checksum_val else 0
            else:
                checksum = int(checksum_val) if checksum_val else 0
        else:
            checksum = 0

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

    DEFAULTS = {
        "sport": 0,
        "dport": 0,
        "seq": 0,
        "ack": 0,
    }

    def __init__(
        self,
        sport: int = 0,
        dport: int = 0,
        seq: int = 0,
        ack: int = 0,
        **kwargs,  # Accept extra fields from GUI
    ):
        """Initialize TCP protocol."""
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
        """Generate Scapy command with only modified fields (compared to Scapy defaults)."""
        scapy_defaults = get_scapy_defaults("TCP")
        params = []
        
        for field_name, value in self.fields.items():
            scapy_default = scapy_defaults.get(field_name)
            
            if scapy_default is not None:
                if isinstance(scapy_default, int):
                    try:
                        is_different = int(value) != scapy_default
                    except (ValueError, TypeError):
                        is_different = True
                else:
                    is_different = str(value) != str(scapy_default)
            else:
                is_different = bool(value)
            
            if is_different:
                params.append(f"{field_name}={value}")
        
        if params:
            return f"TCP({', '.join(params)})"
        return "TCP()"

    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with TCP header."""
        sport = int(self.fields["sport"])
        dport = int(self.fields["dport"])
        seq = int(self.fields["seq"])
        ack = int(self.fields["ack"])
        data_offset_flags = 0x5018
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
        """Initialize UDP protocol."""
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
        """Generate Scapy command with only modified fields (compared to Scapy defaults)."""
        scapy_defaults = get_scapy_defaults("UDP")
        params = []
        
        for field_name, value in self.fields.items():
            scapy_default = scapy_defaults.get(field_name)
            
            if scapy_default is not None:
                if isinstance(scapy_default, int):
                    try:
                        is_different = int(value) != scapy_default
                    except (ValueError, TypeError):
                        is_different = True
                else:
                    is_different = str(value) != str(scapy_default)
            else:
                is_different = bool(value)
            
            if is_different:
                params.append(f"{field_name}={value}")
        
        if params:
            return f"UDP({', '.join(params)})"
        return "UDP()"

    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with UDP header."""
        sport = int(self.fields["sport"])
        dport = int(self.fields["dport"])
        length = 8 + len(data)
        checksum = 0

        header = struct.pack(">HHHH", sport, dport, length, checksum)
        return header + data
