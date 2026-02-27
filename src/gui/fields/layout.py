"""Field layout management for protocol configuration.

Handles responsive layout of field widgets.
"""

import tkinter as tk
from tkinter import ttk
from typing import Any, Dict, List, Optional

from src.core.protocol.scapy_adapter import FieldInfo


class FieldLayout:
    """Manage responsive layout of protocol fields."""

    # Width threshold for switching to two-column layout
    TWO_COLUMN_THRESHOLD = 500
    # Minimum fields required for two-column layout
    MIN_FIELDS_FOR_TWO_COLUMN = 5

    def __init__(self, parent_frame: tk.Widget):
        """Initialize layout manager.

        Args:
            parent_frame: Parent container widget
        """
        self.parent = parent_frame
        self.fields_frame: Optional[ttk.Frame] = None
        self._current_width = 0

    def create_container(self) -> ttk.Frame:
        """Create the fields container frame.

        Returns:
            Container frame
        """
        self.fields_frame = ttk.Frame(self.parent)
        self.fields_frame.grid(row=0, column=0, sticky="nsew")

        # Configure parent to expand
        self.parent.columnconfigure(0, weight=1)
        self.parent.rowconfigure(0, weight=1)

        # Configure columns for responsive layout
        for i in range(4):
            self.fields_frame.columnconfigure(i, weight=1)

        return self.fields_frame

    def should_use_two_columns(self, num_fields: int) -> bool:
        """Determine if two-column layout should be used.

        Args:
            num_fields: Number of fields to display

        Returns:
            True if two-column layout should be used
        """
        if self.fields_frame is None:
            return False

        width = self.fields_frame.winfo_width()
        if width == 0:
            # Not yet rendered, use single column as default
            return False

        return (
            width > self.TWO_COLUMN_THRESHOLD
            and num_fields >= self.MIN_FIELDS_FOR_TWO_COLUMN
        )

    def calculate_field_positions(
        self, fields: List[FieldInfo], use_two_columns: bool
    ) -> List[tuple[int, int]]:
        """Calculate row and column positions for fields.

        Args:
            fields: List of field definitions
            use_two_columns: Whether to use two-column layout

        Returns:
            List of (row, column) tuples
        """
        positions = []
        total_fields = len(fields)

        if use_two_columns:
            # Split fields between two columns
            # Row indices start from 1 to leave row 0 for the header
            fields_per_col = (total_fields + 1) // 2
            for i in range(total_fields):
                col = 0 if i < fields_per_col else 2
                row = i if i < fields_per_col else i - fields_per_col
                positions.append((row + 1, col))  # +1 for header at row 0
        else:
            # Single column layout
            # Row indices start from 1 to leave row 0 for the header
            for i in range(total_fields):
                positions.append((i + 1, 0))  # +1 for header at row 0

        return positions

    def clear(self) -> None:
        """Clear all widgets from the layout."""
        if self.fields_frame and self._widget_exists(self.fields_frame):
            for widget in self.fields_frame.winfo_children():
                if self._widget_exists(widget):
                    widget.destroy()
    
    def _widget_exists(self, widget) -> bool:
        """Check if a widget still exists."""
        try:
            widget.winfo_exists()
            return True
        except tk.TclError:
            return False
