"""Scapy protocol adapter for dynamic field introspection.

This module provides abstracted field handling for any Scapy protocol.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Type

# Scapy field type mapping to GUI widget types
FIELD_TYPE_MAP = {
    "MACField": "mac",
    "IPField": "ip",
    "SourceIPField": "ip",
    "DestIPField": "ip",
    "ShortField": "short",
    "ShortEnumField": "short",
    "ByteField": "byte",
    "ByteEnumField": "byte",
    "IntField": "int",
    "XShortField": "hex_short",
    "XByteField": "hex_byte",
    "FlagsField": "flags",
    "StrField": "string",
    "StrFixedLenField": "string",
    "StrLenField": "string",
}

# Auto-calculated fields by Scapy
AUTO_CALCULATED_FIELDS = {
    "Ether": [],
    "IP": ["len", "chksum"],
    "TCP": ["chksum", "dataofs"],
    "UDP": ["len", "chksum"],
    "VXLAN": [],
}


@dataclass
class FieldInfo:
    """Information about a protocol field."""

    name: str
    field_type: str  # GUI widget type
    default: Any
    auto_calculated: bool
    description: str
    min_value: Optional[int] = None
    max_value: Optional[int] = None
    choices: Optional[List[tuple]] = None  # For enum fields


class ScapyProtocolAdapter:
    """Adapter to introspect Scapy protocol fields for any protocol."""

    def __init__(self):
        self._protocol_cache: Dict[str, List[FieldInfo]] = {}
        self._class_cache: Dict[str, Type] = {}
        self._load_scapy_protocols()

    def _load_scapy_protocols(self) -> None:
        """Load available Scapy protocol classes."""
        try:
            from scapy.all import (
                Ether, IP, TCP, UDP, ARP, ICMP,
                IPv6, GRE, VXLAN, DHCP, DNS, LLC,
            )

            self.protocols = {
                "Ether": Ether,
                "IP": IP,
                "TCP": TCP,
                "UDP": UDP,
                "ARP": ARP,
                "ICMP": ICMP,
                "IPv6": IPv6,
                "GRE": GRE,
                "VXLAN": VXLAN,
                "DHCP": DHCP,
                "DNS": DNS,
                "LLC": LLC,
            }
        except ImportError:
            self.protocols = {}

    def get_available_protocols(self) -> List[str]:
        """Get list of available protocol names."""
        return list(self.protocols.keys())

    def get_protocol_class(self, protocol_name: str) -> Optional[Type]:
        """Get Scapy protocol class by name."""
        return self.protocols.get(protocol_name)

    def get_protocol_fields(self, protocol_name: str) -> List[FieldInfo]:
        """Get all fields for a protocol with Scapy defaults."""
        if protocol_name in self._protocol_cache:
            return self._protocol_cache[protocol_name]

        if protocol_name not in self.protocols:
            return []

        protocol_cls = self.protocols[protocol_name]
        self._class_cache[protocol_name] = protocol_cls
        fields = []

        # Get field descriptors from Scapy
        if hasattr(protocol_cls, "fields_desc"):
            for field_desc in protocol_cls.fields_desc:
                field_info = self._parse_field_desc(protocol_name, field_desc)
                if field_info:
                    fields.append(field_info)

        self._protocol_cache[protocol_name] = fields
        return fields

    def _parse_field_desc(self, protocol_name: str, field_desc) -> Optional[FieldInfo]:
        """Parse a Scapy field descriptor into FieldInfo."""
        field_name = getattr(field_desc, "name", None)
        if not field_name:
            return None

        # Get field type
        field_type_class = field_desc.__class__.__name__
        widget_type = FIELD_TYPE_MAP.get(field_type_class, "string")

        # Check if auto-calculated by Scapy
        auto_calculated = field_name in AUTO_CALCULATED_FIELDS.get(protocol_name, [])

        # Get Scapy's default value
        default = getattr(field_desc, "default", None)
        if default is None:
            default = ""

        # Handle enum fields (get choices but treat as regular short/byte type)
        choices = None
        if hasattr(field_desc, "i2s"):
            enum_dict = field_desc.i2s
            if enum_dict:
                choices = [(k, v) for k, v in enum_dict.items()]

        # Get value range
        min_val = getattr(field_desc, "min", None)
        max_val = getattr(field_desc, "max", None)

        return FieldInfo(
            name=field_name,
            field_type=widget_type,
            default=default,
            auto_calculated=auto_calculated,
            description=f"{protocol_name}.{field_name}",
            min_value=min_val,
            max_value=max_val,
            choices=choices,
        )

    def get_field_type(self, field) -> str:
        """Map Scapy field type to GUI widget type."""
        field_type_class = field.__class__.__name__
        return FIELD_TYPE_MAP.get(field_type_class, "string")

    def get_scapy_defaults(self, protocol_name: str) -> Dict[str, Any]:
        """Get all Scapy default values for a protocol."""
        fields = self.get_protocol_fields(protocol_name)
        return {f.name: f.default for f in fields}

    def get_auto_calculated_fields(self, protocol_name: str) -> List[str]:
        """Get list of auto-calculated field names."""
        return AUTO_CALCULATED_FIELDS.get(protocol_name, [])
