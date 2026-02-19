"""Tests for ActionHistory module."""

import pytest

from src.core.action_history import ActionHistory, Action


class TestAction:
    """Test Action dataclass."""

    def test_action_creation(self) -> None:
        """Test creating Action instance."""
        action = Action(
            action_type="add",
            protocol_name="IP",
            protocol_data={"src": "192.168.1.1"},
            index=0
        )
        assert action.action_type == "add"
        assert action.protocol_name == "IP"
        assert action.protocol_data == {"src": "192.168.1.1"}
        assert action.index == 0


class TestActionHistory:
    """Test ActionHistory functionality."""

    def test_create_empty(self) -> None:
        """Test creating empty action history."""
        history = ActionHistory()
        assert len(history.history) == 0
        assert history.current_index == -1
        assert history.can_undo() is False
        assert history.can_redo() is False

    def test_add_action(self) -> None:
        """Test adding action to history."""
        history = ActionHistory()
        history.add_action("add", "IP", {"src": "192.168.1.1"}, 0)
        
        assert len(history.history) == 1
        assert history.current_index == 0
        assert history.can_undo() is True

    def test_undo(self) -> None:
        """Test undo operation."""
        history = ActionHistory()
        history.add_action("add", "IP", {"src": "192.168.1.1"}, 0)
        
        action = history.undo()
        assert action is not None
        assert action.action_type == "add"
        assert action.protocol_name == "IP"
        assert history.can_undo() is False
        assert history.can_redo() is True

    def test_redo(self) -> None:
        """Test redo operation."""
        history = ActionHistory()
        history.add_action("add", "IP", {"src": "192.168.1.1"}, 0)
        history.undo()
        
        action = history.redo()
        assert action is not None
        assert action.action_type == "add"
        assert history.can_redo() is False

    def test_undo_nothing(self) -> None:
        """Test undo when nothing to undo."""
        history = ActionHistory()
        action = history.undo()
        assert action is None

    def test_redo_nothing(self) -> None:
        """Test redo when nothing to redo."""
        history = ActionHistory()
        action = history.redo()
        assert action is None

    def test_max_history(self) -> None:
        """Test max history limit."""
        history = ActionHistory(max_history=3)
        
        for i in range(5):
            history.add_action("action", f"Protocol{i}", {"i": i}, i)
        
        # Should only keep last 3
        assert len(history.history) == 3

    def test_clear(self) -> None:
        """Test clearing history."""
        history = ActionHistory()
        history.add_action("add", "IP", {}, 0)
        history.add_action("remove", "TCP", {}, 1)
        
        history.clear()
        
        assert len(history.history) == 0
        assert history.current_index == -1
        assert history.can_undo() is False

    def test_add_after_undo(self) -> None:
        """Test adding action after undo clears redo stack."""
        history = ActionHistory()
        history.add_action("action1", "P1", {}, 0)
        history.add_action("action2", "P2", {}, 1)
        history.undo()
        
        # Add new action - should clear redo
        history.add_action("action3", "P3", {}, 1)
        
        assert len(history.history) == 2
        assert history.can_redo() is False

    def test_get_current_position(self) -> None:
        """Test getting current position."""
        history = ActionHistory()
        history.add_action("test", "IP", {"data": "value"}, 0)
        
        position = history.get_current_position()
        # get_current_position returns current_index + 1 (1-based)
        assert position == 1

    def test_get_current_position_empty(self) -> None:
        """Test getting current position from empty history."""
        history = ActionHistory()
        position = history.get_current_position()
        # Empty: current_index = -1, so position = 0
        assert position == 0

    def test_multiple_undo_redo(self) -> None:
        """Test multiple undo and redo operations."""
        history = ActionHistory()
        
        # Add 3 actions
        for i in range(3):
            history.add_action("add", f"P{i}", {"i": i}, i)
        
        # Undo all
        for i in range(3):
            action = history.undo()
            assert action is not None
        
        assert history.can_undo() is False
        
        # Redo all
        for i in range(3):
            action = history.redo()
            assert action is not None
        
        assert history.can_redo() is False

    def test_deep_copy(self) -> None:
        """Test that protocol data is deep copied."""
        history = ActionHistory()
        data = {"nested": {"value": 1}}
        
        history.add_action("add", "IP", data, 0)
        
        # Modify original data
        data["nested"]["value"] = 999
        
        # History should not be affected
        assert history.history[0].protocol_data["nested"]["value"] == 1

    def test_trim_from_middle(self) -> None:
        """Test that adding in middle trims correctly."""
        history = ActionHistory()
        
        history.add_action("a1", "P1", {}, 0)
        history.add_action("a2", "P2", {}, 1)
        history.add_action("a3", "P3", {}, 2)
        
        # Undo to middle
        history.undo()
        
        # Add new action
        history.add_action("a4", "P4", {}, 2)
        
        # Should have a1, a2, a4
        assert len(history.history) == 3
        assert history.history[2].protocol_name == "P4"
