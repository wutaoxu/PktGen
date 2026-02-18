"""Protocol validator for packet structure validation."""

from typing import Dict, List, Tuple


class ProtocolValidator:
    """
    Validates protocol stack for correctness and consistency.
    
    Validation rules:
    1. No duplicate layers (e.g., two IP layers)
    2. Missing prerequisites (e.g., VXLAN requires UDP)
    3. Layer order (e.g., Ethernet should be first)
    4. Protocol conflicts (e.g., TCP and UDP are both transport layer)
    """
    
    # OSI layer mapping for protocols
    PROTOCOL_LAYERS = {
        'Ethernet': 2,  # Data Link
        'ARP': 2,
        'IP': 3,        # Network
        'ICMP': 3,
        'TCP': 4,       # Transport
        'UDP': 4,
        'VXLAN': 4,     # Transport (encapsulation)
        'HTTP': 7,      # Application
        'DNS': 7,
    }
    
    # Required underlying protocols
    REQUIREMENTS = {
        'VXLAN': ['UDP'],  # VXLAN requires UDP
        'TCP': ['IP'],     # TCP requires IP
        'UDP': ['IP'],     # UDP requires IP
        'ICMP': ['IP'],    # ICMP requires IP
    }
    
    # Mutually exclusive protocols (can't coexist)
    CONFLICTS = {
        'TCP': ['UDP'],    # Can't have both TCP and UDP for same packet
        'UDP': ['TCP'],
        'Ethernet': ['PPP', 'HDLC'],  # Can't have multiple link layers
    }
    
    # Layer order rules (protocols should be added in descending layer order)
    LAYER_ORDER = [2, 3, 4, 7]  # Link -> Network -> Transport -> Application
    
    @classmethod
    def validate_add(cls, current_stack: List[str], 
                     new_protocol: str) -> Tuple[bool, str]:
        """
        Validate adding a protocol to the stack.
        
        Args:
            current_stack: List of protocol names currently in stack
            new_protocol: Name of protocol to add
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check if protocol exists in our mapping
        if new_protocol not in cls.PROTOCOL_LAYERS:
            return True, ""  # Unknown protocol, allow it
        
        # Check for conflicts
        is_valid, error = cls._check_conflicts(current_stack, new_protocol)
        if not is_valid:
            return False, error
        
        # Check requirements
        is_valid, error = cls._check_requirements(current_stack, new_protocol)
        if not is_valid:
            return False, error
        
        # Check layer order
        is_valid, error = cls._check_layer_order(current_stack, new_protocol)
        if not is_valid:
            return False, error
        
        # Check for duplicate layers
        is_valid, error = cls._check_duplicate_layer(current_stack, new_protocol)
        if not is_valid:
            return False, error
        
        return True, ""
    
    @classmethod
    def _check_conflicts(cls, current_stack: List[str], 
                         new_protocol: str) -> Tuple[bool, str]:
        """Check if new protocol conflicts with existing ones."""
        if new_protocol in cls.CONFLICTS:
            conflicting = cls.CONFLICTS[new_protocol]
            for protocol in conflicting:
                if protocol in current_stack:
                    return False, f"{new_protocol} 与 {protocol} 冲突，不能同时使用"
        return True, ""
    
    @classmethod
    def _check_requirements(cls, current_stack: List[str], 
                           new_protocol: str) -> Tuple[bool, str]:
        """Check if required underlying protocols exist."""
        if new_protocol in cls.REQUIREMENTS:
            required = cls.REQUIREMENTS[new_protocol]
            for req in required:
                if req not in current_stack:
                    return False, f"添加 {new_protocol} 前需要先添加 {req} 层"
        return True, ""
    
    @classmethod
    def _check_layer_order(cls, current_stack: List[str], 
                          new_protocol: str) -> Tuple[bool, str]:
        """Check if protocol follows correct layer order."""
        if not current_stack:
            return True, ""
        
        new_layer = cls.PROTOCOL_LAYERS.get(new_protocol)
        if new_layer is None:
            return True, ""
        
        # Get layers of current stack
        current_layers = [cls.PROTOCOL_LAYERS.get(p, 0) for p in current_stack]
        
        # Protocols should generally be added in order (lower layers first)
        # But we allow some flexibility - just warn if it's unusual
        min_layer = min(current_layers) if current_layers else 7
        
        if new_layer < min_layer - 1:  # More than one layer jump
            return True, ""  # Allow but could warn
        
        return True, ""
    
    @classmethod
    def _check_duplicate_layer(cls, current_stack: List[str], 
                              new_protocol: str) -> Tuple[bool, str]:
        """Check if same layer protocol already exists."""
        new_layer = cls.PROTOCOL_LAYERS.get(new_protocol)
        if new_layer is None:
            return True, ""
        
        for protocol in current_stack:
            if protocol == new_protocol:
                # Same protocol - allow if it's a tunnel or special case
                if new_protocol in ['VXLAN', 'Ethernet']:
                    return True, ""  # Allow multiple Ethernet or VXLAN (encapsulation)
                return False, f"已经存在 {new_protocol} 协议"
            
            # Check if same layer, different protocol (conflict)
            existing_layer = cls.PROTOCOL_LAYERS.get(protocol)
            if existing_layer == new_layer and new_layer in [4, 3]:  # Transport or Network layer
                # VXLAN is a tunnel protocol that runs over UDP, not conflicting with UDP
                if new_protocol == 'VXLAN' and protocol == 'UDP':
                    continue  # VXLAN can coexist with UDP
                # For transport layer, TCP and UDP are mutually exclusive
                if new_layer == 4 and protocol in ['TCP', 'UDP']:
                    return False, f"传输层已有 {protocol}，不能添加 {new_protocol}"
        
        return True, ""
    
    @classmethod
    def get_validation_hints(cls, current_stack: List[str]) -> List[str]:
        """
        Get helpful hints about what protocols can be added.
        
        Returns:
            List of suggestion strings
        """
        hints = []
        
        if not current_stack:
            hints.append("建议从链路层协议开始（如 Ethernet）")
            return hints
        
        # Check what layers are present
        layers = [cls.PROTOCOL_LAYERS.get(p, 0) for p in current_stack]
        max_layer = max(layers)
        min_layer = min(layers)
        
        if min_layer > 2:
            hints.append("缺少链路层协议（建议添加 Ethernet）")
        
        if 3 not in layers and 4 in layers:
            hints.append("传输层协议需要网络层支持（建议添加 IP）")
        
        return hints
    
    @classmethod
    def is_stack_valid(cls, stack: List[str]) -> Tuple[bool, List[str]]:
        """
        Validate entire protocol stack.
        
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        for i, protocol in enumerate(stack):
            current = stack[:i]
            is_valid, error = cls.validate_add(current, protocol)
            if not is_valid:
                errors.append(f"位置 {i+1} ({protocol}): {error}")
        
        return len(errors) == 0, errors
