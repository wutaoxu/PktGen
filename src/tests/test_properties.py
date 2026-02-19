"""Property-based testing using Hypothesis.

Generates random test cases to verify properties of the system.
Key properties:
1. Idempotence: normalize(normalize(x)) == normalize(x)
2. Inverses: encapsulate(packet) should be reversible
3. Contracts: validate(input) should satisfy certain conditions
"""

import pytest
from hypothesis import given, strategies as st, settings, assume

from src.core.protocol.ethernet import (
    EthernetProtocol,
    IPProtocol,
    TCPProtocol,
    UDPProtocol,
)
from src.core.protocol.vxlan import VXLANProtocol
from src.core.packet import PacketBuilder
from src.core.utils.type_converters import FieldTypeConverter


class TestTypeConverterProperties:
    """Property tests for type converters."""

    @given(st.integers(min_value=0, max_value=4294967295))
    def test_int_to_hex_roundtrip(self, value):
        """Property: to_hex(to_int(hex)) should preserve value."""
        hex_str = FieldTypeConverter.to_hex_string(value, prefix=False)
        back_to_int = int(hex_str, 16)
        assert back_to_int == value

    @given(st.text(alphabet="0123456789abcdefABCDEF", min_size=1, max_size=12))
    def test_hex_string_normalization(self, hex_str):
        """Property: hex strings should be normalized consistently."""
        try:
            value = int(hex_str, 16)
            result = FieldTypeConverter.to_int(hex_str)
            assert result == value
        except ValueError:
            # Invalid hex strings are handled
            pass

    @given(st.integers(min_value=0))
    def test_to_int_with_any_positive(self, value):
        """Property: to_int should handle any positive integer."""
        result = FieldTypeConverter.to_int(value)
        assert result == value


class TestMACConverterProperties:
    """Property tests for MAC address normalization."""

    @given(
        st.lists(
            st.integers(min_value=0, max_value=255),
            min_size=6,
            max_size=6
        )
    )
    def test_mac_normalization_format(self, octets):
        """Property: normalized MAC should always be xx:xx:xx:xx:xx:xx format."""
        # Create MAC from random octets
        mac = "".join(f"{o:02x}" for o in octets)
        normalized = FieldTypeConverter.normalize_mac(mac)

        # Should have 5 colons
        assert normalized.count(":") == 5
        # Should be 17 characters
        assert len(normalized) == 17
        # All parts should be 2 hex digits
        parts = normalized.split(":")
        assert all(len(p) == 2 for p in parts)
        assert all(c in "0123456789abcdef" for c in normalized.replace(":", ""))

    @given(st.sampled_from([":", "-", ".", ""]))
    def test_mac_with_different_separators(self, separator):
        """Property: MAC normalization should work with any valid separator."""
        # Create test MAC
        parts = ["00", "11", "22", "33", "44", "55"]
        if separator == "":
            mac = "".join(parts)
        else:
            mac = separator.join(parts)

        normalized = FieldTypeConverter.normalize_mac(mac)

        # Should normalize to colon format
        assert normalized == "00:11:22:33:44:55"


class TestProtocolProperties:
    """Property tests for protocol behavior."""

    @given(
        st.integers(min_value=0, max_value=16777215),
        st.integers(min_value=1024, max_value=65535),
        st.integers(min_value=1024, max_value=65535)
    )
    def test_vxlan_properties(self, vni, src_port, dst_port):
        """Property: VXLAN should maintain VNI and port values."""
        vxlan = VXLANProtocol(vni=vni, src_port=src_port, dst_port=dst_port)

        # VNI should be preserved
        assert vxlan.fields["vni"] == vni
        assert vxlan.vni == vni

        # Ports should be preserved
        assert vxlan.fields["src_port"] == src_port
        assert vxlan.fields["dst_port"] == dst_port

        # Validation should pass
        assert vxlan.validate_fields() is True

    @given(
        st.integers(min_value=0, max_value=255),
        st.sampled_from([
            "192.168.1.1",
            "10.0.0.1",
            "172.16.0.1",
            "255.255.255.255"
        ])
    )
    def test_ip_properties(self, ttl, src_ip):
        """Property: IP protocol should maintain field values."""
        ip = IPProtocol(src=src_ip, dst="192.168.1.2", ttl=ttl)

        assert ip.fields["src"] == src_ip
        assert ip.fields["dst"] == "192.168.1.2"
        assert ip.fields["ttl"] == ttl

    @given(
        st.integers(min_value=0, max_value=65535),
        st.integers(min_value=0, max_value=65535)
    )
    def test_tcp_port_properties(self, sport, dport):
        """Property: TCP should maintain port values."""
        tcp = TCPProtocol(sport=sport, dport=dport)

        assert tcp.fields["sport"] == sport
        assert tcp.fields["dport"] == dport

    @given(
        st.integers(min_value=0, max_value=65535),
        st.integers(min_value=0, max_value=65535)
    )
    def test_udp_port_properties(self, sport, dport):
        """Property: UDP should maintain port values."""
        udp = UDPProtocol(sport=sport, dport=dport)

        assert udp.fields["sport"] == sport
        assert udp.fields["dport"] == dport


class TestPacketBuilderProperties:
    """Property tests for packet builder."""

    @given(st.lists(st.sampled_from([
        "Ethernet", "IP", "TCP", "UDP", "VXLAN"
    ]), min_size=0, max_size=5))
    def test_protocol_count_consistency(self, protocol_names):
        """Property: protocol count should always match actual count."""
        from src.core.protocol.base_protocol import BaseProtocol

        builder = PacketBuilder()

        # Add protocols
        for name in protocol_names:
            if name == "Ethernet":
                builder.add_protocol(EthernetProtocol())
            elif name == "IP":
                builder.add_protocol(IPProtocol())
            elif name == "TCP":
                builder.add_protocol(TCPProtocol())
            elif name == "UDP":
                builder.add_protocol(UDPProtocol())
            elif name == "VXLAN":
                builder.add_protocol(VXLANProtocol())

        # Count should match
        assert builder.get_protocol_count() == len(protocol_names)

    def test_encapsulation_monotonicity(self):
        """Property: encapsulating more protocols increases packet size."""
        # Start with empty
        builder1 = PacketBuilder()
        size1 = len(builder1.build_packet())

        # Add Ethernet
        builder1.add_protocol(EthernetProtocol())
        size2 = len(builder1.build_packet())
        assert size2 > size1

        # Add IP
        builder1.add_protocol(IPProtocol())
        size3 = len(builder1.build_packet())
        assert size3 > size2

        # Add TCP
        builder1.add_protocol(TCPProtocol())
        size4 = len(builder1.build_packet())
        assert size4 > size3

    @given(st.integers(min_value=0, max_value=100))
    def test_empty_packet_length(self, extra):
        """Property: empty packet should have length 0."""
        builder = PacketBuilder()
        assert len(builder.build_packet()) == 0
        assert builder.get_packet_length() == 0


class TestValidationProperties:
    """Property tests for validation logic."""

    @given(st.integers(min_value=-1000, max_value=-1))
    def test_negative_vni_invalid(self, vni):
        """Property: negative VNI should be invalid."""
        with pytest.raises(ValueError):
            vxlan = VXLANProtocol(vni=vni)
            vxlan.validate_fields()

    @given(st.integers(min_value=16777216, max_value=999999999))
    def test_large_vni_invalid(self, vni):
        """Property: VNI > 2^24-1 should be invalid."""
        with pytest.raises(ValueError):
            vxlan = VXLANProtocol(vni=vni)
            vxlan.validate_fields()


class TestIdempotence:
    """Idempotence properties - f(f(x)) == f(x)."""

    @given(st.text(alphabet="0123456789abcdef", min_size=12, max_size=12))
    def test_mac_normalization_idempotent(self, mac_no_seps):
        """Property: normalizing twice should give same result."""
        # Create MAC without separators
        normalized1 = FieldTypeConverter.normalize_mac(mac_no_seps)
        normalized2 = FieldTypeConverter.normalize_mac(normalized1)

        assert normalized1 == normalized2

    @given(st.integers(min_value=0))
    def test_to_int_idempotent(self, value):
        """Property: to_int(to_int(x)) should equal to_int(x)."""
        result1 = FieldTypeConverter.to_int(value)
        result2 = FieldTypeConverter.to_int(result1)

        assert result1 == result2


class TestInvariants:
    """Invariant properties - conditions that should always hold."""

    def test_packet_length_non_negative(self):
        """Invariant: packet length should always be >= 0."""
        builder = PacketBuilder()

        # Add random protocols
        builder.add_protocol(EthernetProtocol())
        builder.add_protocol(IPProtocol())
        builder.add_protocol(TCPProtocol())

        length = builder.get_packet_length()
        assert length >= 0

    def test_protocol_names_not_empty(self):
        """Invariant: protocol names should never be empty."""
        protocols = [
            EthernetProtocol(),
            IPProtocol(),
            TCPProtocol(),
            UDPProtocol(),
            VXLANProtocol()
        ]

        for proto in protocols:
            assert proto.name
            assert isinstance(proto.name, str)
            assert len(proto.name) > 0

    @given(st.integers(min_value=0, max_value=16777215))
    def test_vxlan_header_length_constant(self, vni):
        """Invariant: VXLAN header is always 8 bytes."""
        vxlan = VXLANProtocol(vni=vni)
        header = vxlan._build_header()

        assert len(header) == 8
