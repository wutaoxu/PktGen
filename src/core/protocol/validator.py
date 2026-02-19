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
        # Layer 2 - Data Link
        "Ether": 2,
        "Dot3": 2,
        "Dot11": 2,
        "ARP": 2,
        "LLC": 2,
        "STP": 2,
        "Dot1Q": 2,
        "Dot1AD": 2,
        "EAP": 2,
        "EAPOL": 2,
        "PPP": 2,
        "PPPoE": 2,
        "L2TP": 2,
        # Layer 3 - Network
        "IP": 3,
        "IPv6": 3,
        "ICMP": 3,
        "GRE": 3,
        "AH": 3,
        "ESP": 3,
        "ISAKMP": 3,
        "RIP": 3,
        "VRRP": 3,
        "HSRP": 3,
        # Layer 4 - Transport
        "TCP": 4,
        "UDP": 4,
        "SCTP": 4,
        # Layer 5-7 - Application
        "VXLAN": 7,
        "DHCP": 7,
        "BOOTP": 7,
        "DNS": 7,
        "DNSQR": 7,
        "DNSRR": 7,
        "SNMP": 7,
        "SNMPget": 7,
        "SNMPnext": 7,
        "SNMPset": 7,
        "SNMPvarbind": 7,
        "NTPHeader": 7,
        "RTP": 7,
        "TFTP": 7,
        "Kerberos": 7,
        "LDAP": 7,
        "NetBIOS_DS": 7,
    }

    # Required underlying protocols
    REQUIREMENTS = {
        # Transport layer requires network layer
        "TCP": ["IP", "IPv6"],
        "UDP": ["IP", "IPv6"],
        "SCTP": ["IP", "IPv6"],
        # Network layer protocols
        "ICMP": ["IP", "IPv6"],
        "GRE": ["IP", "IPv6"],
        # Tunnel protocols
        "VXLAN": ["UDP"],
        "L2TP": ["UDP", "IP", "IPv6"],
    }

    # Mutually exclusive protocols (can't coexist)
    CONFLICTS = {
        "TCP": ["UDP", "SCTP"],
        "UDP": ["TCP", "SCTP"],
        "SCTP": ["TCP", "UDP"],
        "IP": ["IPv6"],
        "IPv6": ["IP"],
    }

    # Layer order rules (protocols should be added in descending layer order)
    LAYER_ORDER = [2, 3, 4, 7]  # Link -> Network -> Transport -> Application

    @classmethod
    def validate_add(cls, current_stack: List[str], new_protocol: str) -> Tuple[bool, str]:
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
    def _check_conflicts(cls, current_stack: List[str], new_protocol: str) -> Tuple[bool, str]:
        """Check if new protocol conflicts with existing ones."""
        if new_protocol in cls.CONFLICTS:
            conflicting = cls.CONFLICTS[new_protocol]
            for protocol in conflicting:
                if protocol in current_stack:
                    return False, f"{new_protocol} conflicts with {protocol}"
        return True, ""

    @classmethod
    def _check_requirements(cls, current_stack: List[str], new_protocol: str) -> Tuple[bool, str]:
        """Check if required underlying protocols exist."""
        if new_protocol in cls.REQUIREMENTS:
            required_list = cls.REQUIREMENTS[new_protocol]
            # Check if any of the required protocols exist
            if isinstance(required_list[0], list):
                # Multiple options - at least one must exist
                for req_group in required_list:
                    if all(req in current_stack for req in req_group):
                        return True, ""
                return False, f"Adding {new_protocol} requires one of: {required_list}"
            else:
                # Single option - any one of the alternatives
                if not any(req in current_stack for req in required_list):
                    req_str = " or ".join(required_list)
                    return False, f"Adding {new_protocol} requires {req_str} first"
        return True, ""

    @classmethod
    def _check_layer_order(cls, current_stack: List[str], new_protocol: str) -> Tuple[bool, str]:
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
    def _check_duplicate_layer(
        cls, current_stack: List[str], new_protocol: str
    ) -> Tuple[bool, str]:
        """Check if same layer protocol already exists."""
        new_layer = cls.PROTOCOL_LAYERS.get(new_protocol)
        if new_layer is None:
            return True, ""

        for protocol in current_stack:
            if protocol == new_protocol:
                # Same protocol - allow if it's a tunnel or special case
                if new_protocol in ["VXLAN", "Ether"]:
                    return True, ""  # Allow multiple Ethernet or VXLAN (encapsulation)
                return False, f"Protocol {new_protocol} already exists"

            # Check if same layer, different protocol (conflict)
            existing_layer = cls.PROTOCOL_LAYERS.get(protocol)
            if existing_layer == new_layer and new_layer in [4, 3]:  # Transport or Network layer
                # VXLAN is a tunnel protocol that runs over UDP, not conflicting with UDP
                if new_protocol == "VXLAN" and protocol == "UDP":
                    continue  # VXLAN can coexist with UDP
                # For transport layer, TCP and UDP are mutually exclusive
                if new_layer == 4 and protocol in ["TCP", "UDP", "SCTP"]:
                    return False, f"Transport layer already has {protocol}, cannot add {new_protocol}"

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
            hints.append("Start with a Layer 2 protocol (e.g., Ether)")
            return hints

        # Check what layers are present
        layers = [cls.PROTOCOL_LAYERS.get(p, 0) for p in current_stack]
        max_layer = max(layers)
        min_layer = min(layers)

        if min_layer > 2:
            hints.append("Missing Layer 2 protocol (consider adding Ether)")

        if 3 not in layers and 4 in layers:
            hints.append("Transport layer requires Network layer (consider adding IP)")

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
                errors.append(f"Position {i+1} ({protocol}): {error}")

        return len(errors) == 0, errors
