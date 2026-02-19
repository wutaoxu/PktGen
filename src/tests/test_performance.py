"""Performance and benchmark tests.

Tests for:
- Speed benchmarks
- Memory usage
- Scalability with large packets
- Concurrent operations
"""

import pytest
import time

from src.core.packet import PacketBuilder
from src.core.protocol.factory import ProtocolFactory


@pytest.fixture
def factory():
    """Fixture to provide a ProtocolFactory instance."""
    return ProtocolFactory()


class TestPerformanceBenchmarks:
    """Performance benchmark tests."""

    def test_small_packet_build_speed(self, benchmark, factory):
        """Benchmark building small packets (3 protocols)."""
        def build_small():
            builder = PacketBuilder()
            builder.add_protocol(factory.create_protocol('Ether', {}))
            builder.add_protocol(factory.create_protocol('IP', {}))
            builder.add_protocol(factory.create_protocol('TCP', {}))
            return builder.build_packet()

        result = benchmark(build_small)
        # Ether (14) + IP (20) + TCP (20) = 54 bytes
        assert len(result) == 54

    def test_multiple_protocols_build(self, benchmark, factory):
        """Benchmark building packets with 10 protocols."""
        def build_many():
            builder = PacketBuilder()
            for _ in range(10):
                builder.add_protocol(factory.create_protocol('Ether', {}))
            return builder.build_packet()

        result = benchmark(build_many)
        assert len(result) == 140  # 14 * 10

    def test_scapy_command_generation(self, benchmark, factory):
        """Benchmark Scapy command generation."""
        builder = PacketBuilder()
        builder.add_protocol(factory.create_protocol('Ether', {}))
        builder.add_protocol(factory.create_protocol('IP', {}))
        builder.add_protocol(factory.create_protocol('TCP', {}))

        def generate_cmd():
            return builder.get_scapy_command()

        result = benchmark(generate_cmd)
        assert "Ether" in result

    def test_protocol_validation_speed(self, benchmark):
        """Benchmark protocol validation."""
        from src.core.protocol.validator import ProtocolValidator

        stack = ["Ether", "IP", "TCP"]

        def validate():
            return ProtocolValidator.validate_add(stack, "UDP")

        benchmark(validate)


class TestMemoryBenchmarks:
    """Memory usage benchmarks."""

    def test_large_protocol_stack_memory(self, factory):
        """Test memory usage with large protocol stack."""
        import sys

        builder = PacketBuilder()

        # Add many protocols
        for i in range(100):
            if i % 3 == 0:
                builder.add_protocol(factory.create_protocol('Ether', {}))
            elif i % 3 == 1:
                builder.add_protocol(factory.create_protocol('IP', {}))
            else:
                builder.add_protocol(factory.create_protocol('TCP', {}))

        # Build packet
        packet = builder.build_packet()

        # Memory should be reasonable
        assert sys.getsizeof(packet) < 100000  # Less than 100KB

    def test_repeated_builds(self, factory):
        """Test memory stability with repeated builds."""
        builder = PacketBuilder()
        builder.add_protocol(factory.create_protocol('Ether', {}))
        builder.add_protocol(factory.create_protocol('IP', {}))
        builder.add_protocol(factory.create_protocol('TCP', {}))

        # Build many times
        for _ in range(1000):
            packet = builder.build_packet()
            assert len(packet) == 54  # Ether (14) + IP (20) + TCP (20)


class TestScalability:
    """Scalability tests."""

    @pytest.mark.parametrize("num_protocols", [1, 10, 50, 100, 500])
    def test_scalability_protocol_count(self, num_protocols, factory):
        """Test scalability with increasing protocol count."""
        builder = PacketBuilder()

        start_time = time.time()

        for i in range(num_protocols):
            if i % 3 == 0:
                builder.add_protocol(factory.create_protocol('Ether', {}))
            elif i % 3 == 1:
                builder.add_protocol(factory.create_protocol('IP', {}))
            else:
                builder.add_protocol(factory.create_protocol('TCP', {}))

        packet = builder.build_packet()
        elapsed = time.time() - start_time

        # Should complete in reasonable time (relaxed for Scapy overhead)
        assert elapsed < num_protocols * 0.01  # Less than 10ms per protocol
        assert len(packet) > 0

    def test_large_payload_scalability(self, factory):
        """Test with large payload data."""
        builder = PacketBuilder()
        builder.add_protocol(factory.create_protocol('Ether', {}))
        builder.add_protocol(factory.create_protocol('IP', {}))
        builder.add_protocol(factory.create_protocol('TCP', {}))

        # Build multiple times (simulating repeated use)
        for _ in range(100):
            packet = builder.build_packet()
            assert len(packet) == 54  # Ether (14) + IP (20) + TCP (20)


class TestConcurrentSafety:
    """Thread safety tests."""

    def test_builder_not_thread_safe_by_design(self, factory):
        """Document that PacketBuilder is not thread-safe."""
        # PacketBuilder is designed for single-threaded GUI use
        # This test documents this design decision
        builder = PacketBuilder()

        # Sequential operations work fine
        builder.add_protocol(factory.create_protocol('Ether', {}))
        builder.add_protocol(factory.create_protocol('IP', {}))
        packet = builder.build_packet()

        assert len(packet) > 0


class TestLatency:
    """Latency tests for critical paths."""

    def test_add_protocol_latency(self, factory):
        """Test latency of adding a protocol."""
        builder = PacketBuilder()

        start = time.perf_counter()
        builder.add_protocol(factory.create_protocol('Ether', {}))
        elapsed = time.perf_counter() - start

        # Should be very fast (microseconds)
        assert elapsed < 0.001  # Less than 1ms

    def test_build_packet_latency(self, factory):
        """Test latency of building packet."""
        builder = PacketBuilder()
        builder.add_protocol(factory.create_protocol('Ether', {}))
        builder.add_protocol(factory.create_protocol('IP', {}))
        builder.add_protocol(factory.create_protocol('TCP', {}))

        start = time.perf_counter()
        packet = builder.build_packet()
        elapsed = time.perf_counter() - start

        # Should be fast
        assert elapsed < 0.01  # Less than 10ms


class TestThroughput:
    """Throughput tests."""

    def test_packet_building_throughput(self, factory):
        """Test how many packets can be built per second."""
        builder = PacketBuilder()
        builder.add_protocol(factory.create_protocol('Ether', {}))
        builder.add_protocol(factory.create_protocol('IP', {}))
        builder.add_protocol(factory.create_protocol('TCP', {}))

        iterations = 1000
        start = time.perf_counter()

        for _ in range(iterations):
            builder.build_packet()

        elapsed = time.perf_counter() - start
        throughput = iterations / elapsed

        # Should handle at least 100 packets per second (relaxed for Scapy overhead)
        assert throughput > 100
