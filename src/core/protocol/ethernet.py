"""Ethernet protocol implementation using dataclasses.

This module provides protocol implementations using Python dataclasses
for better type safety and reduced boilerplate code.
"""

import struct
from dataclasses import dataclass, field
from typing import Optional

from src.core.protocol.base_protocol import BaseProtocol


@dataclass
class EthernetProtocol(BaseProtocol):
    """Ethernet II protocol implementation.
    
    Attributes:
        src: Source MAC address (default: 00:11:22:33:44:55)
        dst: Destination MAC address (default: ff:ff:ff:ff:ff:ff)
        type: EtherType field (default: 0x0800 for IPv4)
    """
    
    src: str = "00:11:22:33:44:55"
    dst: str = "ff:ff:ff:ff:ff:ff"
    type: int = 0x0800
    
    def __post_init__(self):
        """Initialize base class after dataclass init."""
        super().__init__(
            "Ethernet",
            {
                "src": self.src,
                "dst": self.dst,
                "type": self.type,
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


@dataclass
class IPProtocol(BaseProtocol):
    """IPv4 protocol implementation.
    
    Attributes:
        src: Source IP address (default: 192.168.1.100)
        dst: Destination IP address (default: 192.168.1.1)
        ttl: Time to live (default: 64)
        chksum: Checksum value (optional, auto-calculated if None)
    """
    
    src: str = "192.168.1.100"
    dst: str = "192.168.1.1"
    ttl: int = 64
    chksum: Optional[int] = None
    
    def __post_init__(self):
        """Initialize base class after dataclass init."""
        fields = {
            "src": self.src,
            "dst": self.dst,
            "ttl": self.ttl,
        }
        if self.chksum is not None:
            fields["chksum"] = self.chksum
        super().__init__("IP", fields)
    
    def _ip_to_bytes(self, ip: str) -> bytes:
        """Convert IP address string to bytes."""
        return bytes(int(x) for x in ip.split("."))
    
    def validate_fields(self) -> bool:
        """Validate IP fields."""
        return True
    
    def to_scapy_command(self) -> str:
        """Generate Scapy command with modified fields."""
        params = []
        
        for field_name, value in self.fields.items():
            if field_name == "chksum":
                if value is not None:
                    params.append(f"chksum={value}")
                continue
            
            if field_name in ["src", "dst"]:
                params.append(f"{field_name}='{value}'")
            else:
                params.append(f"{field_name}={value}")
        
        if params:
            return f"IP({', '.join(params)})"
        return "IP()"
    
    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with IP header."""
        version_ihl = 0x45  # Version 4, IHL 5 (20 bytes)
        tos = 0
        total_length = 20 + len(data)
        identification = 0
        flags_offset = 0x4000  # Don't fragment
        ttl = int(self.fields["ttl"])
        protocol = 6 if data.startswith(b"\x00\x00") else 17  # TCP or UDP
        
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


@dataclass
class TCPProtocol(BaseProtocol):
    """TCP protocol implementation.
    
    Attributes:
        sport: Source port (default: 0)
        dport: Destination port (default: 0)
        seq: Sequence number (default: 0)
        ack: Acknowledgment number (default: 0)
    """
    
    sport: int = 0
    dport: int = 0
    seq: int = 0
    ack: int = 0
    
    def __post_init__(self):
        """Initialize base class after dataclass init."""
        super().__init__(
            "TCP",
            {
                "sport": self.sport,
                "dport": self.dport,
                "seq": self.seq,
                "ack": self.ack,
            },
        )
    
    def validate_fields(self) -> bool:
        """Validate TCP fields."""
        return True
    
    def to_scapy_command(self) -> str:
        """Generate Scapy command with modified fields."""
        params = []
        
        for field_name, value in self.fields.items():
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
        data_offset_flags = 0x5018  # 5 (20 bytes header) + PSH + ACK flags
        window = 65535
        checksum = 0
        urgent = 0
        
        header = struct.pack(
            ">HHIIHHHH",
            sport, dport, seq, ack, data_offset_flags, window, checksum, urgent
        )
        
        return header + data


@dataclass
class UDPProtocol(BaseProtocol):
    """UDP protocol implementation.
    
    Attributes:
        sport: Source port (default: 0)
        dport: Destination port (default: 0)
    """
    
    sport: int = 0
    dport: int = 0
    
    def __post_init__(self):
        """Initialize base class after dataclass init."""
        super().__init__(
            "UDP",
            {
                "sport": self.sport,
                "dport": self.dport,
            },
        )
    
    def validate_fields(self) -> bool:
        """Validate UDP fields."""
        return True
    
    def to_scapy_command(self) -> str:
        """Generate Scapy command with modified fields."""
        params = []
        
        for field_name, value in self.fields.items():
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


# Backward compatibility - keep get_scapy_defaults available
def get_scapy_defaults(protocol_name: str) -> dict:
    """Get Scapy default values for a protocol."""
    try:
        from scapy.all import IP, TCP, UDP, Ether
        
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
