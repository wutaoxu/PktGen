"""Tests for ActionHistory module."""

import pytest

from src.core.action_history import ActionHistory


class TestActionHistory:
    """Test ActionHistory functionality."""

    def test_create_empty(self) -> None:
        """Test creating empty action history."""
        history = ActionHistory()
        assert len(history.actions) == 0
        assert history.current_index == -1
        assert history.can_undo() is False
        assert history.can_redo() is False

    def test_add_action(self) -> None:
        """Test adding action to history."""
        history = ActionHistory()
        history.add_action("add_protocol", {"name": "IP"})
        
        assert len(history.actions) == 1
        assert history.current_index == 0
        assert history.can_undo() is True

    def test_undo(self) -> None:
        """Test undo operation."""
        history = ActionHistory()
        history.add_action("add_protocol", {"name": "IP"})
        
        action = history.undo()
        assert action is not None
        assert action["type"] == "add_protocol"
        assert history.can_undo() is False
        assert history.can_redo() is True

    def test_redo(self) -> None:
        """Test redo operation."""
        history = ActionHistory()
        history.add_action("add_protocol", {"name": "IP"})
        history.undo()
        
        action = history.redo()
        assert action is not None
        assert action["type"] == "add_protocol"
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
            history.add_action("action", {"i": i})
        
        # Should only keep last 3
        assert len(history.actions) == 3

    def test_clear(self) -> None:
        """Test clearing history."""
        history = ActionHistory()
        history.add_action("add", {})
        history.add_action("remove", {})
        
        history.clear()
        
        assert len(history.actions) == 0
        assert history.current_index == -1
        assert history.can_undo() is False

    def test_add_after_undo(self) -> None:
        """Test adding action after undo clears redo stack."""
        history = ActionHistory()
        history.add_action("action1", {})
        history.add_action("action2", {})
        history.undo()
        
        # Add new action - should clear redo
        history.add_action("action3", {})
        
        assert len(history.actions) == 2
        assert history.can_redo() is False

    def test_get_current_action(self) -> None:
        """Test getting current action."""
        history = ActionHistory()
        history.add_action("test", {"data": "value"})
        
        action = history.get_current_action()
        assert action is not None
        assert action["type"] == "test"

    def test_get_current_action_empty(self) -> None:
        """Test getting current action from empty history."""
        history = ActionHistory()
        action = history.get_current_action()
        assert action is None
