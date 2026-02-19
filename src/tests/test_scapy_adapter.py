"""Tests for ScapyProtocolAdapter."""

import pytest

from src.core.protocol.scapy_adapter import ScapyProtocolAdapter, FieldInfo


class TestFieldInfo:
    """Test FieldInfo dataclass."""

    def test_field_info_creation(self) -> None:
        """Test creating FieldInfo instance."""
        field = FieldInfo(
            name="test_field",
            field_type="int",
            default=0,
            auto_calculated=False,
            description="Test field",
            min_value=0,
            max_value=100
        )
        assert field.name == "test_field"
        assert field.field_type == "int"
        assert field.default == 0
        assert field.min_value == 0
        assert field.max_value == 100
        assert field.auto_calculated is False

    def test_field_info_defaults(self) -> None:
        """Test FieldInfo with default values for optional fields."""
        field = FieldInfo(
            name="simple",
            field_type="string",
            default="",
            auto_calculated=False,
            description="Simple field"
        )
        assert field.name == "simple"
        assert field.field_type == "string"
        assert field.default == ""
        assert field.min_value is None
        assert field.max_value is None
        assert field.choices is None


class TestScapyProtocolAdapter:
    """Test ScapyProtocolAdapter functionality."""

    def test_create_adapter(self) -> None:
        """Test creating adapter instance."""
        adapter = ScapyProtocolAdapter()
        assert adapter is not None
        assert isinstance(adapter.protocols, dict)

    def test_get_protocol_fields_ethernet(self) -> None:
        """Test getting Ethernet fields."""
        adapter = ScapyProtocolAdapter()
        fields = adapter.get_protocol_fields("Ethernet")
        
        assert len(fields) > 0
        field_names = [f.name for f in fields]
        assert "src" in field_names
        assert "dst" in field_names
        assert "type" in field_names

    def test_get_protocol_fields_ip(self) -> None:
        """Test getting IP fields."""
        adapter = ScapyProtocolAdapter()
        fields = adapter.get_protocol_fields("IP")
        
        assert len(fields) > 0
        field_names = [f.name for f in fields]
        assert "src" in field_names
        assert "dst" in field_names
        assert "ttl" in field_names

    def test_get_protocol_fields_tcp(self) -> None:
        """Test getting TCP fields."""
        adapter = ScapyProtocolAdapter()
        fields = adapter.get_protocol_fields("TCP")
        
        assert len(fields) > 0
        field_names = [f.name for f in fields]
        assert "sport" in field_names
        assert "dport" in field_names

    def test_get_protocol_fields_udp(self) -> None:
        """Test getting UDP fields."""
        adapter = ScapyProtocolAdapter()
        fields = adapter.get_protocol_fields("UDP")
        
        assert len(fields) > 0
        field_names = [f.name for f in fields]
        assert "sport" in field_names
        assert "dport" in field_names

    def test_get_protocol_fields_vxlan(self) -> None:
        """Test getting VXLAN fields."""
        adapter = ScapyProtocolAdapter()
        fields = adapter.get_protocol_fields("VXLAN")
        
        assert len(fields) > 0
        field_names = [f.name for f in fields]
        assert "vni" in field_names

    def test_get_protocol_fields_invalid(self) -> None:
        """Test getting fields for invalid protocol."""
        adapter = ScapyProtocolAdapter()
        fields = adapter.get_protocol_fields("InvalidProtocol")
        assert fields == []

    def test_get_default_value_ethernet_src(self) -> None:
        """Test getting default Ethernet src."""
        adapter = ScapyProtocolAdapter()
        default = adapter.get_default_value("Ethernet", "src")
        assert default is not None

    def test_get_default_value_ip_ttl(self) -> None:
        """Test getting default IP TTL."""
        adapter = ScapyProtocolAdapter()
        default = adapter.get_default_value("IP", "ttl")
        assert default == 64

    def test_get_default_value_invalid(self) -> None:
        """Test getting default for invalid field."""
        adapter = ScapyProtocolAdapter()
        default = adapter.get_default_value("IP", "invalid_field")
        assert default == ""

    def test_get_auto_calculated_fields(self) -> None:
        """Test getting auto-calculated fields list."""
        adapter = ScapyProtocolAdapter()
        fields = adapter.get_auto_calculated_fields("IP")
        assert "len" in fields
        assert "chksum" in fields

    def test_is_auto_calculated(self) -> None:
        """Test checking if field is auto-calculated."""
        adapter = ScapyProtocolAdapter()
        assert adapter.is_auto_calculated("IP", "chksum") is True
        assert adapter.is_auto_calculated("IP", "ttl") is False

    def test_get_available_protocols(self) -> None:
        """Test getting available protocols."""
        adapter = ScapyProtocolAdapter()
        protocols = adapter.get_available_protocols()
        assert "Ethernet" in protocols
        assert "IP" in protocols
        assert "TCP" in protocols
        assert "UDP" in protocols

    def test_field_type_mapping(self) -> None:
        """Test field type mapping."""
        from src.core.protocol.scapy_adapter import FIELD_TYPE_MAP
        
        assert FIELD_TYPE_MAP["MACField"] == "mac"
        assert FIELD_TYPE_MAP["IPField"] == "ip"
        assert FIELD_TYPE_MAP["ShortField"] == "short"
        assert FIELD_TYPE_MAP["ByteField"] == "byte"

    def test_auto_calculated_fields(self) -> None:
        """Test auto-calculated fields configuration."""
        from src.core.protocol.scapy_adapter import AUTO_CALCULATED_FIELDS
        
        assert "len" in AUTO_CALCULATED_FIELDS["IP"]
        assert "chksum" in AUTO_CALCULATED_FIELDS["IP"]
        assert "chksum" in AUTO_CALCULATED_FIELDS["TCP"]
        assert "len" in AUTO_CALCULATED_FIELDS["UDP"]

    def test_default_values_config(self) -> None:
        """Test default values configuration."""
        from src.core.protocol.scapy_adapter import DEFAULT_VALUES
        
        assert "Ethernet" in DEFAULT_VALUES
        assert "IP" in DEFAULT_VALUES
        assert DEFAULT_VALUES["IP"]["ttl"] == 64
        assert DEFAULT_VALUES["TCP"]["dport"] == 80

    def test_cache_mechanism(self) -> None:
        """Test that protocol fields are cached."""
        adapter = ScapyProtocolAdapter()
        
        # First call
        fields1 = adapter.get_protocol_fields("IP")
        # Second call should use cache
        fields2 = adapter.get_protocol_fields("IP")
        
        assert fields1 is fields2
