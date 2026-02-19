"""Main field manager for protocol configuration.

This is a refactored version of FieldGenerator with better separation of concerns.
"""

import tkinter as tk
from tkinter import ttk
from typing import Any, Dict, List, Optional

from src.core.protocol.scapy_adapter import FieldInfo, ScapyProtocolAdapter
from src.gui.fields.layout import FieldLayout
from src.gui.fields.persistence import FieldPersistence
from src.gui.widgets.field_widgets import create_field_widget


class FieldManager:
    """Manage protocol field configuration widgets.

    This class coordinates field generation, layout, and persistence.
    It replaces the monolithic FieldGenerator with a cleaner architecture.
    """

    def __init__(self, config_dir: str = "src/config"):
        """Initialize field manager.

        Args:
            config_dir: Directory for configuration files
        """
        self.adapter = ScapyProtocolAdapter()
        self.persistence = FieldPersistence(config_dir)
        self.layout: Optional[FieldLayout] = None

        self._current_widgets: Dict[str, Any] = {}
        self._current_protocol = ""
        self._current_fields: Dict[str, FieldInfo] = {}
        self._is_updating = False
        self._resize_after_id: Optional[str] = None

    def generate_fields(
        self, protocol_name: str, parent_frame: tk.Widget
    ) -> Dict[str, Any]:
        """Generate all field widgets for a protocol.

        Args:
            protocol_name: Name of the protocol
            parent_frame: Parent container widget

        Returns:
            Dictionary mapping field names to their widgets
        """
        self._current_protocol = protocol_name

        # Clear existing widgets
        for widget in parent_frame.winfo_children():
            widget.destroy()

        self._current_widgets.clear()

        # Get field definitions
        fields = self.adapter.get_protocol_fields(protocol_name)
        if not fields:
            self._show_error_message(parent_frame, protocol_name)
            return {}

        # Save field definitions for later comparison
        self._current_fields = {f.name: f for f in fields}

        # Create layout
        self.layout = FieldLayout(parent_frame)
        container = self.layout.create_container()

        # Create header
        self._create_header(container, protocol_name)

        # Create field widgets
        self._create_field_widgets(container, fields, protocol_name)

        # Setup resize handler
        self._setup_resize_handler(parent_frame, fields, protocol_name)

        return self._current_widgets

    def _create_header(self, parent: tk.Widget, protocol_name: str) -> None:
        """Create protocol header label."""
        header = ttk.Label(
            parent, text=f"{protocol_name} - 协议配置", font=("Microsoft YaHei", 11, "bold")
        )
        header.grid(row=0, column=0, columnspan=4, pady=(0, 10), sticky="ew")

    def _create_field_widgets(
        self, parent: tk.Widget, fields: List[FieldInfo], protocol_name: str
    ) -> None:
        """Create widgets for all fields."""
        use_two_columns = self.layout.should_use_two_columns(len(fields))
        positions = self.layout.calculate_field_positions(fields, use_two_columns)

        for i, field in enumerate(fields):
            row, col = positions[i]
            self._create_single_field(parent, field, row, col, protocol_name)

    def _create_single_field(
        self,
        parent: tk.Widget,
        field: FieldInfo,
        row: int,
        col: int,
        protocol_name: str,
    ) -> None:
        """Create a single field widget."""
        # Field label
        label_text = field.name
        if field.auto_calculated:
            label_text += " (自动)"

        label = ttk.Label(parent, text=f"{label_text}:", width=12, anchor="e")
        label.grid(row=row, column=col, sticky="e", padx=(5, 2), pady=3)

        # Create appropriate widget
        widget_kwargs = {"width": 25}

        if field.field_type in ["short", "byte", "int"]:
            widget_kwargs["min_val"] = field.min_value
            widget_kwargs["max_val"] = field.max_value
        elif field.field_type == "flags":
            widget_kwargs["flags"] = [
                ("S", "SYN"),
                ("A", "ACK"),
                ("P", "PSH"),
                ("R", "RST"),
                ("F", "FIN"),
                ("U", "URG"),
            ]
        elif field.field_type in ["short_enum", "byte_enum"]:
            widget_kwargs["choices"] = field.choices or []

        # Create widget
        widget = create_field_widget(field.field_type, parent, **widget_kwargs)
        widget.grid(row=row, column=col + 1, sticky="w", padx=(2, 15), pady=3)

        # Set default value
        default_value = self._get_default_value(protocol_name, field)
        if hasattr(widget, "set"):
            widget.set(str(default_value) if default_value is not None else "")

        # Store widget reference
        self._current_widgets[field.name] = widget

    def _get_default_value(self, protocol_name: str, field: FieldInfo) -> Any:
        """Get default value for a field."""
        # 1. Check user preferences
        user_default = self.persistence.get_default(protocol_name, field.name)
        if user_default is not None:
            return user_default

        # 2. Use Scapy default
        return field.default

    def _setup_resize_handler(
        self, parent: tk.Widget, fields: List[FieldInfo], protocol_name: str
    ) -> None:
        """Setup handler for resize events."""

        def on_resize(event: tk.Event) -> None:
            if event.widget != parent or self._is_updating:
                return

            # Cancel pending resize
            if self._resize_after_id:
                parent.after_cancel(self._resize_after_id)

            # Debounce: wait 100ms after resize ends
            self._resize_after_id = parent.after(
                100, lambda: self._handle_resize(fields, protocol_name)
            )

        parent.bind("<Configure>", on_resize)

    def _handle_resize(self, fields: List[FieldInfo], protocol_name: str) -> None:
        """Handle resize event."""
        self._resize_after_id = None

        if not self.layout or not self.layout.fields_frame:
            return

        # Save current values
        saved_values = {
            name: widget.get()
            for name, widget in self._current_widgets.items()
            if hasattr(widget, "get")
        }

        # Recreate fields with new layout
        self._is_updating = True
        try:
            # Check if layout still exists before clearing
            if self.layout and hasattr(self.layout, 'fields_frame') and self.layout.fields_frame:
                try:
                    self.layout.fields_frame.winfo_exists()
                    self.layout.clear()
                    self._current_widgets.clear()
                    self._create_field_widgets(self.layout.fields_frame, fields, protocol_name)
                except tk.TclError:
                    # Widget was destroyed, skip resize
                    pass

            # Restore values
            for name, value in saved_values.items():
                if name in self._current_widgets:
                    widget = self._current_widgets[name]
                    if hasattr(widget, "set"):
                        widget.set(value)
        finally:
            self._is_updating = False

    def _show_error_message(self, parent: tk.Widget, protocol_name: str) -> None:
        """Show error message when fields cannot be loaded."""
        label = ttk.Label(
            parent,
            text=f"无法加载 {protocol_name} 的字段信息",
            foreground="red",
        )
        label.grid(row=0, column=0, pady=20)

    def collect_values(self) -> Dict[str, Any]:
        """Collect field values that differ from Scapy defaults.
        
        Only returns fields where the user has modified the value from
        Scapy's default. This ensures the generated Scapy command only
        includes explicitly set fields.
        
        Returns:
            Dictionary mapping field names to their modified values
        """
        values = {}
        
        for field_name, widget in self._current_widgets.items():
            if not hasattr(widget, "get"):
                continue
                
            current_val = widget.get()
            field_info = self._current_fields.get(field_name)
            
            if not field_info:
                continue
            
            # Get Scapy default value
            default_val = field_info.default
            
            # Convert current value to appropriate type for comparison
            converted_val = self._convert_value(current_val, field_info.field_type, default_val)
            
            # Only include if value differs from default
            if converted_val is not None and converted_val != default_val:
                values[field_name] = converted_val
        
        return values
    
    def _convert_value(self, value: str, field_type: str, default_val: Any = None) -> Any:
        """Convert string value to appropriate type based on field type.
        
        Args:
            value: String value from widget
            field_type: Type of the field
            default_val: The default value for type inference
            
        Returns:
            Converted value or None if empty/invalid
        """
        if not value or value.strip() == "":
            return None
        
        try:
            # Handle bytes type (e.g., b'')
            if isinstance(default_val, bytes):
                # If value looks like b'...', extract content
                if value.startswith("b'") and value.endswith("'"):
                    inner = value[2:-1]
                    return inner.encode() if inner else b''
                return value.encode() if value else b''
            
            # Handle FlagValue type
            if field_type == "flags":
                return value if value else None
            
            # Handle numeric types based on field_type OR default_val type
            if field_type in ["short", "byte", "int"] or isinstance(default_val, int):
                # Handle hex values (0x prefix) and decimal
                return int(value, 0)
            elif field_type in ["hex_short", "hex_byte"]:
                return int(value, 16) if value.startswith("0x") else int(value)
            elif field_type == "string":
                return value
            else:
                return value
        except (ValueError, TypeError):
            return value  # Return as-is if conversion fails

    def reset_to_defaults(self, protocol_name: str) -> None:
        """Reset all fields to their default values."""
        fields = self.adapter.get_protocol_fields(protocol_name)

        for field in fields:
            if field.name in self._current_widgets:
                widget = self._current_widgets[field.name]
                default_value = field.default
                if hasattr(widget, "set"):
                    widget.set(str(default_value) if default_value is not None else "")

    def save_user_preferences(self, protocol_name: str) -> None:
        """Save current field values as user preferences."""
        values = self.collect_values()

        for field_name, value in values.items():
            self.persistence.set_default(protocol_name, field_name, value)

        self.persistence.save_defaults()
