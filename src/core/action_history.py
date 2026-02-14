"""Action history manager for undo/redo functionality."""

import copy
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Action:
    """Represents a single action in the history."""
    action_type: str  # 'add', 'remove', 'move', 'clear'
    protocol_name: str
    protocol_data: Dict[str, Any]  # Field values
    index: int  # Position in the stack
    timestamp: float = field(default_factory=lambda: __import__('time').time())


class ActionHistory:
    """
    Manages undo/redo history for packet building actions.
    
    Supports up to 20 actions (configurable).
    """
    
    def __init__(self, max_history: int = 20):
        self.max_history = max_history
        self.history: List[Action] = []
        self.current_index = -1
    
    def add_action(self, action_type: str, protocol_name: str, 
                   protocol_data: Dict[str, Any], index: int) -> None:
        """
        Add a new action to history.
        
        Args:
            action_type: Type of action ('add', 'remove', 'move', 'clear')
            protocol_name: Name of the protocol
            protocol_data: Complete field data (deep copied)
            index: Position in the protocol stack
        """
        # Remove any actions after current index (we're branching)
        if self.current_index < len(self.history) - 1:
            self.history = self.history[:self.current_index + 1]
        
        # Create action with deep copy of data
        action = Action(
            action_type=action_type,
            protocol_name=protocol_name,
            protocol_data=copy.deepcopy(protocol_data),
            index=index
        )
        
        # Add to history
        self.history.append(action)
        
        # Trim if exceeds max
        if len(self.history) > self.max_history:
            self.history.pop(0)
        else:
            self.current_index += 1
    
    def can_undo(self) -> bool:
        """Check if undo is possible."""
        return self.current_index >= 0
    
    def can_redo(self) -> bool:
        """Check if redo is possible."""
        return self.current_index < len(self.history) - 1
    
    def undo(self) -> Optional[Action]:
        """
        Undo the last action.
        
        Returns:
            The action that was undone, or None if can't undo
        """
        if not self.can_undo():
            return None
        
        action = self.history[self.current_index]
        self.current_index -= 1
        return action
    
    def redo(self) -> Optional[Action]:
        """
        Redo the previously undone action.
        
        Returns:
            The action that was redone, or None if can't redo
        """
        if not self.can_redo():
            return None
        
        self.current_index += 1
        return self.history[self.current_index]
    
    def clear(self) -> None:
        """Clear all history."""
        self.history.clear()
        self.current_index = -1
    
    def get_undo_description(self) -> str:
        """Get description of action that would be undone."""
        if not self.can_undo():
            return ""
        action = self.history[self.current_index]
        descriptions = {
            'add': f'添加 {action.protocol_name}',
            'remove': f'删除 {action.protocol_name}',
            'move': f'移动 {action.protocol_name}',
            'clear': '清空所有协议',
        }
        return descriptions.get(action.action_type, action.action_type)
    
    def get_redo_description(self) -> str:
        """Get description of action that would be redone."""
        if not self.can_redo():
            return ""
        action = self.history[self.current_index + 1]
        descriptions = {
            'add': f'添加 {action.protocol_name}',
            'remove': f'删除 {action.protocol_name}',
            'move': f'移动 {action.protocol_name}',
            'clear': '清空所有协议',
        }
        return descriptions.get(action.action_type, action.action_type)
    
    def get_history_count(self) -> int:
        """Get total number of actions in history."""
        return len(self.history)
    
    def get_current_position(self) -> int:
        """Get current position in history (0-based)."""
        return self.current_index + 1
