"""Pytest configuration for PktGen."""

import pytest


@pytest.fixture(scope="session")
def test_data_dir() -> str:
    """Provide test data directory path."""
    return "src/tests/data"


# TODO: Uncomment after implementing PacketBuilder
# @pytest.fixture
# def packet_builder():
#     """Provide a fresh packet builder instance."""
#     from src.core.packet import PacketBuilder
#     return PacketBuilder()


# TODO: Uncomment after implementing TunnelManager
# @pytest.fixture
# def tunnel_manager():
#     """Provide a fresh tunnel manager instance."""
#     from src.core.tunnel_manager import TunnelManager
#     return TunnelManager()
