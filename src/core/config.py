"""Centralized configuration management for PktGen.

This module provides a centralized location for all configuration constants,
default values, and auto-calculated field definitions.
"""

from dataclasses import dataclass
from typing import Dict, Any, Set, FrozenSet


@dataclass(frozen=True)
class ProtocolDefaults:
    """Default values for supported protocols."""

    ETHERNET: Dict[str, Any] = None
    IP: Dict[str, Any] = None
    TCP: Dict[str, Any] = None
    UDP: Dict[str, Any] = None
    VXLAN: Dict[str, Any] = None

    def __post_init__(self):
        # Initialize default values (workaround for mutable defaults in dataclass)
        object.__setattr__(
            self,
            "ETHERNET",
            {"src": "00:11:22:33:44:55", "dst": "ff:ff:ff:ff:ff:ff", "type": 36864},
        )
        object.__setattr__(
            self,
            "IP",
            {
                "version": 4,
                "ihl": 5,
                "tos": 0,
                "len": "",  # Auto-calculated
                "id": 1,
                "flags": "",
                "frag": 0,
                "ttl": 64,
                "proto": 0,
                "chksum": "",  # Auto-calculated
                "src": "192.168.1.100",
                "dst": "192.168.1.1",
                "options": "[]",
            },
        )
        object.__setattr__(
            self,
            "TCP",
            {
                "sport": 0,
                "dport": 0,
                "seq": 0,
                "ack": 0,
            },
        )
        object.__setattr__(
            self,
            "UDP",
            {
                "sport": 0,
                "dport": 0,
            },
        )
        object.__setattr__(
            self,
            "VXLAN",
            {
                "flags": 8,
                "reserved": 0,
                "vni": 100,
                "reserved2": 0,
            },
        )


@dataclass(frozen=True)
class AutoCalculatedFields:
    """Fields that are automatically calculated by Scapy."""

    ETHERNET: FrozenSet[str] = frozenset()
    IP: FrozenSet[str] = frozenset({"len", "chksum"})
    TCP: FrozenSet[str] = frozenset({"chksum"})
    UDP: FrozenSet[str] = frozenset({"len", "chksum"})
    VXLAN: FrozenSet[str] = frozenset()


@dataclass(frozen=True)
class FieldTypeMapping:
    """Mapping from Scapy field types to GUI widget types."""

    MAPPING: Dict[str, str] = None

    def __post_init__(self):
        object.__setattr__(
            self,
            "MAPPING",
            {
                "MACField": "mac",
                "IPField": "ip",
                "SourceIPField": "ip",
                "DestIPField": "ip",
                "ShortField": "short",
                "ShortEnumField": "short_enum",
                "ByteField": "byte",
                "ByteEnumField": "byte_enum",
                "IntField": "int",
                "XShortField": "hex_short",
                "XByteField": "hex_byte",
                "FlagsField": "flags",
                "StrField": "string",
                "StrFixedLenField": "string_fixed",
                "StrLenField": "string_len",
            },
        )


# Protocol accepted fields (fields that protocol classes actually accept in __init__)
# These are the fields that should be collected from GUI and passed to protocol constructors
PROTOCOL_ACCEPTED_FIELDS = {
    "Ethernet": {"src", "dst", "type"},
    "IP": {"src", "dst", "ttl", "chksum"},
    "TCP": {"sport", "dport", "seq", "ack"},
    "UDP": {"sport", "dport"},
    "VXLAN": {"vni", "flags"},
    "GRE": {"protocol_type", "chksum", "key", "sequence"},
    "IP-in-IP": {"inner_protocol"},
}

# Global instances
PROTOCOL_DEFAULTS = ProtocolDefaults()
AUTO_CALCULATED_FIELDS = AutoCalculatedFields()
FIELD_TYPE_MAPPING = FieldTypeMapping()
