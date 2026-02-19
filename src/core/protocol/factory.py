"""Generic protocol factory for creating protocol instances from Scapy fields.

This module provides a factory for creating protocol instances dynamically
from Scapy protocol classes, supporting any protocol that Scapy supports.
"""

from typing import Any, Dict, Optional, Type

from src.core.protocol.base_protocol import BaseProtocol
from src.core.protocol.scapy_adapter import ScapyProtocolAdapter


class GenericProtocol(BaseProtocol):
    """Generic protocol implementation that works with any Scapy protocol.
    
    This class dynamically adapts to any Scapy protocol class and provides
    the necessary interface for the PacketBuilder.
    """
    
    def __init__(
        self,
        name: str,
        scapy_class: Type,
        fields: Dict[str, Any],
        scapy_defaults: Dict[str, Any],
    ):
        """Initialize generic protocol.
        
        Args:
            name: Protocol name (e.g., 'IP', 'TCP', 'Ether')
            scapy_class: The Scapy protocol class
            fields: User-modified field values
            scapy_defaults: Scapy's default values for all fields
        """
        super().__init__(name, fields)
        self._scapy_class = scapy_class
        self._scapy_defaults = scapy_defaults
    
    def validate_fields(self) -> bool:
        """Validate protocol fields."""
        # Basic validation - could be extended
        return True
    
    def to_scapy_command(self) -> str:
        """Generate Scapy construction command.
        
        Only includes fields that differ from Scapy defaults.
        """
        params = []
        
        for field_name, value in self.fields.items():
            default_val = self._scapy_defaults.get(field_name)
            
            # Only include if value differs from default
            if value != default_val:
                # Format based on value type
                if isinstance(value, str):
                    params.append(f"{field_name}='{value}'")
                else:
                    params.append(f"{field_name}={value}")
        
        if params:
            return f"{self._scapy_class.__name__}({', '.join(params)})"
        return f"{self._scapy_class.__name__}()"
    
    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with this protocol header.
        
        Builds the protocol header using Scapy and prepends it to the data.
        """
        try:
            # Prepare kwargs for Scapy (only include modified fields)
            kwargs = {}
            for field_name, value in self.fields.items():
                # Skip empty values
                if value == "" or value is None:
                    continue
                
                # Get default to compare
                default_val = self._scapy_defaults.get(field_name)
                
                # Only include if different from default
                if value != default_val:
                    kwargs[field_name] = value
            
            # Create Scapy layer and build packet
            layer = self._scapy_class(**kwargs)
            
            # If there's payload data, add it
            if data:
                # For protocols that have payload, we need to handle this differently
                # For now, just return the header bytes
                packet_bytes = bytes(layer)
                return packet_bytes + data
            else:
                return bytes(layer)
                
        except Exception as e:
            print(f"Encapsulation error for {self.name}: {e}")
            # Fallback: return data as-is
            return data


class ProtocolFactory:
    """Factory for creating protocol instances from Scapy classes.
    
    This factory uses the ScapyProtocolAdapter to introspect Scapy protocols
    and create GenericProtocol instances that work with the PacketBuilder.
    """
    
    def __init__(self):
        self.adapter = ScapyProtocolAdapter()
    
    def create_protocol(
        self,
        protocol_name: str,
        field_values: Dict[str, Any],
    ) -> Optional[GenericProtocol]:
        """Create a protocol instance from Scapy class.
        
        Args:
            protocol_name: Name of the protocol (e.g., 'IP', 'TCP')
            field_values: Dictionary of field values (only modified ones)
            
        Returns:
            GenericProtocol instance or None if protocol not found
        """
        # Get Scapy protocol class
        scapy_class = self.adapter.get_protocol_class(protocol_name)
        if not scapy_class:
            return None
        
        # Get Scapy's default values for all fields
        scapy_defaults = self.adapter.get_scapy_defaults(protocol_name)
        
        # Merge user values with defaults
        # User values override defaults
        all_fields = dict(scapy_defaults)
        all_fields.update(field_values)
        
        return GenericProtocol(
            name=protocol_name,
            scapy_class=scapy_class,
            fields=all_fields,
            scapy_defaults=scapy_defaults,
        )
    
    def get_available_protocols(self) -> list:
        """Get list of available protocol names."""
        return self.adapter.get_available_protocols()
    
    def build_packet_scapy(
        self,
        protocols: list,
    ) -> Optional[bytes]:
        """Build packet using Scapy for accurate construction.
        
        Args:
            protocols: List of GenericProtocol instances
            
        Returns:
            Packet bytes or None if construction fails
        """
        try:
            scapy_layers = []
            
            for protocol in protocols:
                # Get Scapy class
                scapy_cls = self.adapter.get_protocol_class(protocol.name)
                if not scapy_cls:
                    continue
                
                # Prepare kwargs for Scapy
                kwargs = {}
                for field_name, value in protocol.fields.items():
                    # Skip empty values
                    if value == "" or value is None:
                        continue
                    
                    # Get default to compare
                    default_val = protocol._scapy_defaults.get(field_name)
                    
                    # Only include if different from default
                    if value != default_val:
                        kwargs[field_name] = value
                
                # Create Scapy layer
                layer = scapy_cls(**kwargs)
                scapy_layers.append(layer)
            
            if not scapy_layers:
                return None
            
            # Combine layers
            packet = scapy_layers[0]
            for layer in scapy_layers[1:]:
                packet = packet / layer
            
            return bytes(packet)
            
        except Exception as e:
            print(f"Scapy build error: {e}")
            return None
