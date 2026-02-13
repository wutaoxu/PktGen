"""Core packet builder implementation."""

from typing import List

from src.core.protocol.base_protocol import BaseProtocol


class PacketBuilder:
    """Core class for building network packets layer by layer.

    This class manages a stack of protocols and provides methods to construct
    the final packet by encapsulating protocols in the correct order.

    Attributes:
        protocols: List of protocol instances to be encapsulated.

    Example:
        >>> builder = PacketBuilder()
        >>> builder.add_protocol(EthernetProtocol())
        >>> builder.add_protocol(IPProtocol())
        >>> packet = builder.build_packet()
        >>> cmd = builder.get_scapy_command()
    """

    def __init__(self) -> None:
        """Initialize empty packet builder."""
        self.protocols: List[BaseProtocol] = []

    def add_protocol(self, protocol: BaseProtocol) -> None:
        """Add a protocol to the packet structure.

        Args:
            protocol: Protocol instance to add.
        """
        self.protocols.append(protocol)

    def remove_protocol(self, protocol_name: str) -> None:
        """Remove a protocol by name.

        Args:
            protocol_name: Name of the protocol to remove.

        Raises:
            ValueError: If protocol is not found.
        """
        for i, protocol in enumerate(self.protocols):
            if protocol.name == protocol_name:
                self.protocols.pop(i)
                return
        raise ValueError(f"Protocol {protocol_name} not found")

    def clear(self) -> None:
        """Remove all protocols."""
        self.protocols.clear()

    def build_packet(self) -> bytes:
        """Build the final packet by encapsulating all protocols.

        Protocols are encapsulated in reverse order (innermost first).

        Returns:
            Bytes containing the complete packet.
        """
        packet_data = b""
        # Encapsulate from innermost to outermost
        for protocol in reversed(self.protocols):
            packet_data = protocol.encapsulate(packet_data)
        return packet_data

    def get_scapy_command(self) -> str:
        """Generate Scapy construction command.

        Returns:
            String containing the Scapy command to construct this packet.
        """
        if not self.protocols:
            return ""
        commands = [p.to_scapy_command() for p in self.protocols]
        return "/".join(commands)

    def get_protocol_count(self) -> int:
        """Get the number of protocols in the packet.

        Returns:
            Number of protocols.
        """
        return len(self.protocols)

    def get_protocol_names(self) -> List[str]:
        """Get list of protocol names.

        Returns:
            List of protocol names in order (outer to inner).
        """
        return [p.name for p in self.protocols]

    def get_packet_length(self) -> int:
        """Get total packet length.

        Returns:
            Total length of the packet in bytes.
        """
        return len(self.build_packet())

    def move_protocol(self, protocol_name: str, direction: int) -> None:
        """Move a protocol up or down in the list.

        Args:
            protocol_name: Name of the protocol to move.
            direction: -1 to move up, 1 to move down.

        Raises:
            ValueError: If protocol is not found or cannot be moved.
        """
        for i, protocol in enumerate(self.protocols):
            if protocol.name == protocol_name:
                new_index = i + direction
                if new_index < 0:
                    raise ValueError(f"Protocol {protocol_name} is already at the top")
                if new_index >= len(self.protocols):
                    raise ValueError(f"Protocol {protocol_name} is already at the bottom")
                # Swap protocols
                self.protocols[i], self.protocols[new_index] = (
                    self.protocols[new_index],
                    self.protocols[i],
                )
                return
        raise ValueError(f"Protocol {protocol_name} not found")

    def move_protocol_by_index(self, index: int, direction: int) -> None:
        """Move a protocol up or down in the list by index.

        Args:
            index: Index of the protocol to move.
            direction: -1 to move up, 1 to move down.

        Raises:
            ValueError: If index is invalid or cannot be moved.
        """
        if index < 0 or index >= len(self.protocols):
            raise ValueError(f"Invalid protocol index: {index}")

        new_index = index + direction
        if new_index < 0:
            raise ValueError("Protocol is already at the top")
        if new_index >= len(self.protocols):
            raise ValueError("Protocol is already at the bottom")

        # Swap protocols
        self.protocols[index], self.protocols[new_index] = (
            self.protocols[new_index],
            self.protocols[index],
        )

    def remove_protocol_by_index(self, index: int) -> None:
        """Remove a protocol by index.

        Args:
            index: Index of the protocol to remove.

        Raises:
            ValueError: If index is invalid.
        """
        if index < 0 or index >= len(self.protocols):
            raise ValueError(f"Invalid protocol index: {index}")
        self.protocols.pop(index)
