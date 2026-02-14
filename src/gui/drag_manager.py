"""Drag and drop manager for protocol reordering."""

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional


class DragManager:
    """
    Manages drag and drop functionality for Treeview items.
    
    Usage:
        tree = ttk.Treeview(...)
        drag_manager = DragManager(tree, on_drag_complete_callback)
        drag_manager.enable_drag_drop()
    """
    
    def __init__(self, treeview: ttk.Treeview, 
                 on_drag_complete: Optional[Callable[[int, int], None]] = None):
        """
        Initialize drag manager.
        
        Args:
            treeview: The Treeview widget to enable drag on
            on_drag_complete: Callback when drag completes, receives (from_index, to_index)
        """
        self.treeview = treeview
        self.on_drag_complete = on_drag_complete
        self.drag_data = {
            'item': None,
            'index': -1,
            'y': 0,
        }
        self.drop_indicator: Optional[int] = None
    
    def enable_drag_drop(self) -> None:
        """Enable drag and drop on the treeview."""
        self.treeview.bind('<Button-1>', self._on_drag_start)
        self.treeview.bind('<B1-Motion>', self._on_drag_motion)
        self.treeview.bind('<ButtonRelease-1>', self._on_drag_release)
    
    def disable_drag_drop(self) -> None:
        """Disable drag and drop on the treeview."""
        self.treeview.unbind('<Button-1>')
        self.treeview.unbind('<B1-Motion>')
        self.treeview.unbind('<ButtonRelease-1>')
    
    def _on_drag_start(self, event: tk.Event) -> None:
        """Handle drag start."""
        item = self.treeview.identify_row(event.y)
        if not item:
            return
        
        # Get item index
        items = self.treeview.get_children()
        if item not in items:
            return
        
        self.drag_data['item'] = item
        self.drag_data['index'] = items.index(item)
        self.drag_data['y'] = event.y
        
        # Change cursor
        self.treeview.configure(cursor='hand2')
    
    def _on_drag_motion(self, event: tk.Event) -> None:
        """Handle drag motion - show drop indicator."""
        if not self.drag_data['item']:
            return
        
        # Identify row under cursor
        target = self.treeview.identify_row(event.y)
        if target and target != self.drag_data['item']:
            # Show drop indicator
            self._show_drop_indicator(target)
    
    def _on_drag_release(self, event: tk.Event) -> None:
        """Handle drag release - complete the drag operation."""
        if not self.drag_data['item']:
            return
        
        # Reset cursor
        self.treeview.configure(cursor='')
        
        # Identify drop target
        target = self.treeview.identify_row(event.y)
        items = self.treeview.get_children()
        
        if target and target != self.drag_data['item']:
            from_index = self.drag_data['index']
            to_index = items.index(target)
            
            # Call callback if provided
            if self.on_drag_complete:
                self.on_drag_complete(from_index, to_index)
        
        # Clear drag data
        self.drag_data['item'] = None
        self.drag_data['index'] = -1
        self._hide_drop_indicator()
    
    def _show_drop_indicator(self, item: str) -> None:
        """Show visual indicator for drop target."""
        # Use selection as indicator
        self.treeview.selection_set(item)
        self.drop_indicator = item
    
    def _hide_drop_indicator(self) -> None:
        """Hide drop indicator."""
        if self.drop_indicator:
            self.drop_indicator = None
