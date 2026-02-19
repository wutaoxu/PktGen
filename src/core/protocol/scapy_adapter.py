"""Scapy protocol adapter for dynamic field introspection."""

from dataclasses import dataclass
from typing import Any, Dict, List, NamedTuple, Optional

# Scapy field type mapping to GUI widget types
FIELD_TYPE_MAP = {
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
}

# Fields that are auto-calculated by Scapy
AUTO_CALCULATED_FIELDS = {
    "Ethernet": [],
    "IP": ["len", "chksum"],
    "TCP": ["chksum", "dataofs"],
    "UDP": ["len", "chksum"],
    "VXLAN": [],
}

# Default values for common protocols
DEFAULT_VALUES = {
    "Ethernet": {
        "src": "00:11:22:33:44:55",
        "dst": "ff:ff:ff:ff:ff:ff",
        "type": "0x0800",
    },
    "IP": {
        "version": 4,
        "ihl": 5,
        "tos": 0,
        "len": None,  # Auto
        "id": 1,
        "flags": 0,
        "frag": 0,
        "ttl": 64,
        "proto": None,  # Auto based on next layer
        "chksum": None,  # Auto
        "src": "192.168.1.100",
        "dst": "192.168.1.1",
    },
    "TCP": {
        "sport": 12345,
        "dport": 80,
        "seq": 0,
        "ack": 0,
        "dataofs": None,  # Auto
        "reserved": 0,
        "flags": "S",  # SYN
        "window": 8192,
        "chksum": None,  # Auto
        "urgptr": 0,
    },
    "UDP": {
        "sport": 12345,
        "dport": 53,
        "len": None,  # Auto
        "chksum": None,  # Auto
    },
    "VXLAN": {
        "flags": 0x08,
        "reserved": 0,
        "vni": 100,
        "reserved2": 0,
    },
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
    """Adapter to introspect Scapy protocol fields."""

    def __init__(self):
        self._protocol_cache: Dict[str, List[FieldInfo]] = {}
        self._load_scapy_protocols()

    def _load_scapy_protocols(self) -> None:
        """Load Scapy protocol classes."""
        try:
            from scapy.all import IP, TCP, UDP, Ether

            self.protocols = {
                "Ethernet": Ether,
                "IP": IP,
                "TCP": TCP,
                "UDP": UDP,
            }
            # Try to load VXLAN if available
            try:
                from scapy.all import VXLAN

                self.protocols["VXLAN"] = VXLAN
            except ImportError:
                pass
        except ImportError:
            self.protocols = {}

    def get_protocol_fields(self, protocol_name: str) -> List[FieldInfo]:
        """Get all fields for a protocol."""
        if protocol_name in self._protocol_cache:
            return self._protocol_cache[protocol_name]

        if protocol_name not in self.protocols:
            return []

        protocol_cls = self.protocols[protocol_name]
        fields = []

        # Get field descriptors from Scapy
        if hasattr(protocol_cls, "fields_desc"):
            for field_desc in protocol_cls.fields_desc:
                field_info = self._parse_field_desc(protocol_name, field_desc)
                if field_info:
                    fields.append(field_info)

        # Fallback to default values if Scapy introspection fails
        if not fields and protocol_name in DEFAULT_VALUES:
            for field_name, default_val in DEFAULT_VALUES[protocol_name].items():
                is_auto = default_val is None
                fields.append(
                    FieldInfo(
                        name=field_name,
                        field_type="string",
                        default=default_val if not is_auto else "",
                        auto_calculated=is_auto,
                        description=f"{protocol_name}.{field_name}",
                    )
                )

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

        # Check if auto-calculated
        auto_calculated = field_name in AUTO_CALCULATED_FIELDS.get(protocol_name, [])

        # Get default value
        default = getattr(field_desc, "default", None)
        if default is None and protocol_name in DEFAULT_VALUES:
            default = DEFAULT_VALUES[protocol_name].get(field_name, "")

        # Handle enum fields
        choices = None
        if hasattr(field_desc, "i2s"):
            # Scapy stores enum mappings in i2s (int to string) attribute
            enum_dict = field_desc.i2s
            if enum_dict:
                choices = [(k, v) for k, v in enum_dict.items()]
                widget_type = widget_type.replace("_enum", "")

        # Get value range
        min_val = getattr(field_desc, "min", None)
        max_val = getattr(field_desc, "max", None)

        return FieldInfo(
            name=field_name,
            field_type=widget_type,
            default=default if not auto_calculated else "",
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

    def get_default_value(self, protocol_name: str, field_name: str) -> Any:
        """Get default value for a field."""
        if protocol_name in DEFAULT_VALUES:
            return DEFAULT_VALUES[protocol_name].get(field_name, "")
        return ""

    def get_auto_calculated_fields(self, protocol_name: str) -> List[str]:
        """Get list of auto-calculated field names."""
        return AUTO_CALCULATED_FIELDS.get(protocol_name, [])

    def is_auto_calculated(self, protocol_name: str, field_name: str) -> bool:
        """Check if a field is auto-calculated."""
        return field_name in AUTO_CALCULATED_FIELDS.get(protocol_name, [])

    def get_available_protocols(self) -> List[str]:
        """Get list of available protocol names."""
        return list(self.protocols.keys())
