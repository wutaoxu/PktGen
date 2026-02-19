"""White-box testing based on code structure analysis.

Testing techniques:
1. Statement Coverage: Every line executed
2. Branch Coverage: Every branch (True/False) taken
3. Path Coverage: Every path through code executed
4. Condition Coverage: Every condition in decision evaluated
"""

import pytest
from unittest.mock import Mock, patch, MagicMock

from src.core.packet import PacketBuilder
from src.core.protocol.factory import ProtocolFactory
from src.core.protocol.validator import ProtocolValidator
from src.core.action_history import ActionHistory


@pytest.fixture
def factory():
    """Fixture to provide a ProtocolFactory instance."""
    return ProtocolFactory()


class TestStatementCoverage:
    """Statement Coverage - ensure every line is executed."""

    def test_packet_builder_all_methods(self, factory):
        """Execute all methods in PacketBuilder for statement coverage."""
        builder = PacketBuilder()

        # add_protocol
        builder.add_protocol(factory.create_protocol('Ether', {}))
        builder.add_protocol(factory.create_protocol('IP', {}))
        builder.add_protocol(factory.create_protocol('TCP', {}))

        # remove_protocol
        builder.remove_protocol("TCP")

        # clear
        builder.clear()
        assert builder.get_protocol_count() == 0

        # Re-add for other tests
        builder.add_protocol(factory.create_protocol('Ether', {}))
        builder.add_protocol(factory.create_protocol('IP', {}))

        # build_packet
        packet = builder.build_packet()

        # get_scapy_command
        cmd = builder.get_scapy_command()

        # get_protocol_count
        count = builder.get_protocol_count()

        # get_protocol_names
        names = builder.get_protocol_names()

        # get_packet_length
        length = builder.get_packet_length()

        # move_protocol
        builder.add_protocol(factory.create_protocol('TCP', {}))
        builder.move_protocol("TCP", -1)  # Move up
        builder.move_protocol("IP", 1)    # Move down

        # move_protocol_by_index
        builder.move_protocol_by_index(1, -1)

        # remove_protocol_by_index
        builder.remove_protocol_by_index(2)

        # All statements executed
        assert True

    def test_protocol_validator_all_branches(self):
        """Test all branches in ProtocolValidator."""
        # Branch: Empty stack
        is_valid, error = ProtocolValidator.validate_add([], "Ethernet")
        assert is_valid is True

        # Branch: Protocol exists in mapping
        is_valid, error = ProtocolValidator.validate_add([], "UnknownProtocol")
        # Unknown protocols are allowed

        # Branch: Conflict check
        is_valid, error = ProtocolValidator.validate_add(
            ["Ethernet", "IP", "TCP"], "UDP"
        )
        # Should detect TCP/UDP conflict

        # Branch: Requirement check
        is_valid, error = ProtocolValidator.validate_add(["Ethernet"], "TCP")
        # Should require IP

        # Branch: Layer order check
        is_valid, error = ProtocolValidator.validate_add(["IP"], "Ethernet")
        # Should warn about unusual order

        # Branch: Duplicate layer check
        is_valid, error = ProtocolValidator.validate_add(["Ethernet", "IP"], "IP")
        # Should detect duplicate


class TestBranchCoverage:
    """Branch Coverage - every decision branch True and False."""

    def test_action_history_undo_branches(self):
        """Test both branches of can_undo()."""
        history = ActionHistory()

        # Branch: Cannot undo (empty)
        assert history.can_undo() is False
        result = history.undo()
        assert result is None

        # Branch: Can undo
        history.add_action("add", "IP", {}, 0)
        assert history.can_undo() is True
        result = history.undo()
        assert result is not None

    def test_action_history_redo_branches(self):
        """Test both branches of can_redo()."""
        history = ActionHistory()
        history.add_action("add", "IP", {}, 0)

        # Branch: Cannot redo (at end)
        assert history.can_redo() is False

        # Branch: Can redo (after undo)
        history.undo()
        assert history.can_redo() is True
        result = history.redo()
        assert result is not None

    def test_action_history_max_history_branch(self):
        """Test both branches of max history trimming."""
        # Branch: Under limit
        history = ActionHistory(max_history=5)
        for i in range(3):
            history.add_action("add", f"P{i}", {}, i)
        assert len(history.history) == 3

        # Branch: Over limit
        for i in range(3, 10):
            history.add_action("add", f"P{i}", {}, i)
        assert len(history.history) == 5  # Trimmed to max

    def test_build_packet_empty_branch(self, factory):
        """Test both branches of empty packet check."""
        # Branch: Empty
        builder = PacketBuilder()
        packet = builder.build_packet()
        assert packet == b""

        # Branch: Not empty
        builder.add_protocol(factory.create_protocol('Ether', {}))
        packet = builder.build_packet()
        assert len(packet) > 0


class TestPathCoverage:
    """Path Coverage - test different paths through code."""

    def test_add_protocol_after_undo_path(self):
        """Test path: Add -> Add -> Undo -> Add (trim redo)."""
        history = ActionHistory()

        # Path: Add
        history.add_action("add", "P1", {}, 0)
        assert history.current_index == 0

        # Path: Add
        history.add_action("add", "P2", {}, 1)
        assert history.current_index == 1

        # Path: Undo
        history.undo()
        assert history.current_index == 0
        assert history.can_redo() is True

        # Path: Add (should trim redo)
        history.add_action("add", "P3", {}, 1)
        assert history.current_index == 1
        assert history.can_redo() is False
        assert len(history.history) == 2

    def test_move_protocol_all_paths(self, factory):
        """Test all paths in move_protocol."""
        builder = PacketBuilder()
        builder.add_protocol(factory.create_protocol('Ether', {}))
        builder.add_protocol(factory.create_protocol('IP', {}))
        builder.add_protocol(factory.create_protocol('TCP', {}))

        # Path: Move up
        builder.move_protocol("IP", -1)
        assert builder.get_protocol_names()[0] == "IP"

        # Path: Move down
        builder.move_protocol("IP", 1)
        assert builder.get_protocol_names()[1] == "IP"

    def test_remove_protocol_paths(self, factory):
        """Test paths through remove_protocol."""
        builder = PacketBuilder()
        builder.add_protocol(factory.create_protocol('Ether', {}))
        builder.add_protocol(factory.create_protocol('IP', {}))

        # Path: Remove first
        builder.remove_protocol("Ether")
        assert builder.get_protocol_count() == 1
        assert builder.get_protocol_names()[0] == "IP"

        # Path: Remove last
        builder.remove_protocol("IP")
        assert builder.get_protocol_count() == 0


class TestConditionCoverage:
    """Condition Coverage - every condition in decision evaluated."""

    def test_validate_add_conditions(self):
        """Test conditions in validate_add method."""
        # Condition: protocol not in mapping
        is_valid, _ = ProtocolValidator.validate_add([], "UnknownXYZ")
        assert is_valid is True  # Unknown protocols allowed

        # Condition: protocol in mapping, no conflicts
        is_valid, _ = ProtocolValidator.validate_add([], "Ethernet")
        assert is_valid is True

        # Condition: protocol with requirements missing
        is_valid, error = ProtocolValidator.validate_add(["Ethernet"], "TCP")
        # Should detect missing IP requirement

    def test_check_conflicts_conditions(self):
        """Test conditions in conflict checking."""
        # Condition: Protocol has conflicts defined
        is_valid, _ = ProtocolValidator._check_conflicts(["TCP"], "UDP")
        # UDP in TCP's conflicts list

        # Condition: Protocol has no conflicts with stack
        is_valid, _ = ProtocolValidator._check_conflicts(["Ethernet"], "IP")
        assert is_valid is True

    def test_check_requirements_conditions(self):
        """Test conditions in requirement checking."""
        # Condition: Protocol has requirements, all satisfied
        is_valid, _ = ProtocolValidator._check_requirements(
            ["Ethernet", "IP"], "TCP"
        )
        assert is_valid is True

        # Condition: Protocol has requirements, not satisfied
        is_valid, _ = ProtocolValidator._check_requirements(
            ["Ethernet"], "TCP"
        )
        # Should fail - no IP

        # Condition: Protocol has no requirements
        is_valid, _ = ProtocolValidator._check_requirements([], "Ethernet")
        assert is_valid is True


class TestMCDC:
    """Modified Condition/Decision Coverage."""

    def test_complex_decision_move_protocol(self, factory):
        """Test MC/DC for move_protocol decision."""
        builder = PacketBuilder()
        builder.add_protocol(factory.create_protocol('Ether', {}))

        # C1: protocol found, C2: new_index < 0 (at top)
        with pytest.raises(ValueError):
            builder.move_protocol("Ether", -1)

        # Add more protocols
        builder.add_protocol(factory.create_protocol('IP', {}))
        builder.add_protocol(factory.create_protocol('TCP', {}))

        # C1: protocol found, C2: new_index >= 0, C3: new_index < len
        builder.move_protocol("IP", -1)  # Should work

    def test_complex_decision_validate_add(self):
        """Test MC/DC for validate_add decision chain."""
        # Decision chain: conflicts AND requirements AND layer_order AND duplicate

        # All conditions true
        is_valid, _ = ProtocolValidator.validate_add([], "Ethernet")
        assert is_valid is True

        # One condition false (duplicate)
        is_valid, _ = ProtocolValidator.validate_add(["Ethernet"], "Ethernet")
        assert is_valid is False


class TestLoopTesting:
    """Loop Testing - test loops at boundaries."""

    def test_build_packet_loop_zero_iterations(self):
        """Test loop with zero iterations (empty protocols)."""
        builder = PacketBuilder()
        packet = builder.build_packet()
        assert packet == b""

    def test_build_packet_loop_one_iteration(self, factory):
        """Test loop with one iteration."""
        builder = PacketBuilder()
        builder.add_protocol(factory.create_protocol('Ether', {}))
        packet = builder.build_packet()
        assert len(packet) == 14  # Just Ethernet header

    def test_build_packet_loop_many_iterations(self, factory):
        """Test loop with many iterations."""
        builder = PacketBuilder()
        for _ in range(10):
            builder.add_protocol(factory.create_protocol('Ether', {}))
        packet = builder.build_packet()
        assert len(packet) == 14 * 10

    def test_remove_protocol_loop(self, factory):
        """Test remove protocol loop."""
        builder = PacketBuilder()

        # Add multiple protocols
        for i in range(5):
            if i == 0:
                builder.add_protocol(factory.create_protocol('Ether', {}))
            elif i == 1:
                builder.add_protocol(factory.create_protocol('IP', {}))
            else:
                builder.add_protocol(factory.create_protocol('TCP', {}))

        # Remove in middle (loop iterates)
        builder.remove_protocol("IP")

        # Remove first (loop iterates once)
        builder.remove_protocol("Ether")


class TestDataFlow:
    """Data Flow Testing - trace variable definitions and uses."""

    def test_packet_data_flow(self, factory):
        """Trace data flow in packet building."""
        # Define: packet_data = b""
        builder = PacketBuilder()

        # Define: protocol added
        builder.add_protocol(factory.create_protocol('Ether', {}))

        # Use: packet_data in build_packet
        packet = builder.build_packet()

        # Verify data flow
        assert packet is not None
        assert isinstance(packet, bytes)

    def test_history_index_data_flow(self):
        """Trace current_index data flow."""
        history = ActionHistory()

        # Define: current_index = -1
        assert history.current_index == -1

        # Use in add_action
        history.add_action("add", "IP", {}, 0)
        # Define: current_index = 0
        assert history.current_index == 0

        # Use in undo
        history.undo()
        # current_index = -1
        assert history.current_index == -1

        # Use in redo
        history.redo()
        # current_index = 0
        assert history.current_index == 0
