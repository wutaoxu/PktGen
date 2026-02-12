"""Base protocol class for all network protocols."""

from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseProtocol(ABC):
    """Abstract base class for all network protocols.

    This class defines the interface that all protocol implementations must follow.
    It provides basic field management and abstract methods for protocol-specific
    operations.

    Attributes:
        name: The name of the protocol (e.g., 'Ethernet', 'IP', 'TCP').
        fields: Dictionary containing protocol-specific fields and their values.

    Example:
        >>> protocol = EthernetProtocol()
        >>> protocol.set_field('src_mac', '00:11:22:33:44:55')
        >>> protocol.validate_fields()
        True
    """

    def __init__(self, name: str, fields: Dict[str, Any] | None = None):
        """Initialize a protocol instance.

        Args:
            name: The name of the protocol.
            fields: Optional dictionary of protocol fields. Defaults to empty dict.
        """
        self.name = name
        self.fields = fields or {}

    def get_fields(self) -> Dict[str, Any]:
        """Get all protocol fields.

        Returns:
            Dictionary containing all protocol fields and their values.
        """
        return self.fields.copy()

    def set_field(self, field_name: str, value: Any) -> None:
        """Set a protocol field value.

        Args:
            field_name: The name of the field to set.
            value: The value to assign to the field.
        """
        self.fields[field_name] = value

    @abstractmethod
    def validate_fields(self) -> bool:
        """Validate protocol fields.

        Returns:
            True if all fields are valid, False otherwise.

        Raises:
            ValueError: If any field has an invalid value.
            NotImplementedError: This method must be implemented by subclasses.
        """
        raise NotImplementedError("Subclasses must implement validate_fields()")

    @abstractmethod
    def to_scapy_command(self) -> str:
        """Generate Scapy construction command.

        Returns:
            String containing the Scapy command to construct this protocol.

        Raises:
            NotImplementedError: This method must be implemented by subclasses.
        """
        raise NotImplementedError("Subclasses must implement to_scapy_command()")

    @abstractmethod
    def encapsulate(self, data: bytes) -> bytes:
        """Encapsulate data with this protocol header.

        Args:
            data: The payload data to encapsulate.

        Returns:
            Bytes containing the protocol header followed by the data.

        Raises:
            NotImplementedError: This method must be implemented by subclasses.
        """
        raise NotImplementedError("Subclasses must implement encapsulate()")
