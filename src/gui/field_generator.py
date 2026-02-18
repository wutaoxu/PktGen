"""Dynamic field generator for protocol configuration."""

import json
import os
import tkinter as tk
from tkinter import ttk
from typing import Any, Dict, List, Optional

from src.core.protocol.scapy_adapter import ScapyProtocolAdapter, FieldInfo
from src.gui.widgets.field_widgets import create_field_widget


class FieldGenerator:
    """Generate protocol field configuration widgets dynamically."""
    
    # Field name mapping from Scapy to custom protocol classes
    # Empty mapping means use Scapy field names directly
    FIELD_NAME_MAPPING = {
        'Ethernet': {},  # Use Scapy names: src, dst, type
        'IP': {},  # Use Scapy names directly
        'TCP': {},  # Use Scapy names directly
        'UDP': {},  # Use Scapy names directly
        'VXLAN': {},  # Use Scapy names directly
    }
    
    def __init__(self, config_dir: str = 'src/config'):
        self.adapter = ScapyProtocolAdapter()
        self.config_dir = config_dir
        self.user_defaults = self._load_user_defaults()
        self._current_widgets: Dict[str, Any] = {}
        self._current_protocol = ""
        self._fields_frame = None
        self._is_updating = False  # Flag to prevent recursive updates
        self._resize_after_id = None
        self._last_width = 0
    
    def _load_user_defaults(self) -> Dict[str, Dict[str, Any]]:
        """Load user-saved default values."""
        defaults_file = os.path.join(self.config_dir, 'user_defaults.json')
        if os.path.exists(defaults_file):
            with open(defaults_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _save_user_defaults(self):
        """Save user default values to file."""
        defaults_file = os.path.join(self.config_dir, 'user_defaults.json')
        os.makedirs(self.config_dir, exist_ok=True)
        with open(defaults_file, 'w', encoding='utf-8') as f:
            json.dump(self.user_defaults, f, indent=2, ensure_ascii=False)
    
    def generate_fields(self, protocol_name: str, parent_frame: tk.Widget) -> Dict[str, Any]:
        """
        Generate all field widgets for a protocol.
        
        Returns:
            Dictionary mapping field names to their widgets
        """
        # Store current protocol name for field mapping
        self._current_protocol = protocol_name
        
        # Clear existing widgets
        for widget in parent_frame.winfo_children():
            widget.destroy()
        
        self._current_widgets.clear()
        
        # Get field definitions
        fields = self.adapter.get_protocol_fields(protocol_name)
        if not fields:
            # Show message if no fields
            label = ttk.Label(
                parent_frame, 
                text=f'无法加载 {protocol_name} 的字段信息',
                foreground='red'
            )
            label.pack(pady=20)
            return {}
        
        # Create container with scrollbar for many fields
        container = ttk.Frame(parent_frame)
        container.pack(fill='both', expand=True)
        
        # Create header with protocol info
        header = ttk.Label(
            container,
            text=f'{protocol_name} - 协议配置',
            font=('Microsoft YaHei', 11, 'bold')
        )
        header.pack(fill='x', pady=(0, 10))
        
        # Create fields container with responsive layout
        self._fields_frame = ttk.Frame(container)
        self._fields_frame.pack(fill='both', expand=True)
        
        # Configure columns for responsive layout
        self._fields_frame.columnconfigure(0, weight=1)
        self._fields_frame.columnconfigure(1, weight=1)
        self._fields_frame.columnconfigure(2, weight=1)
        self._fields_frame.columnconfigure(3, weight=1)
        
        self._create_responsive_fields(fields, protocol_name)
        
        # Bind to parent resize for responsive layout with debouncing
        self._resize_after_id = None
        self._last_width = 0
        
        def on_resize(event):
            if event.widget == parent_frame and not self._is_updating:
                # Only process if width is meaningful (>100) and changed
                if event.width < 100 or abs(event.width - self._last_width) < 50:
                    return
                # Cancel pending resize
                if self._resize_after_id:
                    parent_frame.after_cancel(self._resize_after_id)
                
                # Debounce: wait 100ms after resize ends
                self._resize_after_id = parent_frame.after(100, lambda: self._on_parent_resize(fields, protocol_name, event.width))
        
        parent_frame.bind('<Configure>', on_resize)
        
        return self._current_widgets
    
    def _create_responsive_fields(self, fields: List[FieldInfo], protocol_name: str) -> None:
        """Create fields with responsive two-column layout."""
        if self._fields_frame is None or self._is_updating:
            return
        
        self._is_updating = True
        try:
            # Save current user input values before clearing
            saved_values = {}
            for field_name, widget in self._current_widgets.items():
                if hasattr(widget, 'get'):
                    saved_values[field_name] = widget.get()
            
            # Clear existing widgets
            for widget in self._fields_frame.winfo_children():
                widget.destroy()
            self._current_widgets.clear()
            
            # Get available width
            canvas_width = self._fields_frame.winfo_width()
            # Default to single column if width not yet calculated
            use_two_columns = canvas_width > 500 if canvas_width > 0 else False
            
            # Calculate fields per column
            total_fields = len(fields)
            if use_two_columns and total_fields > 4:
                fields_per_col = (total_fields + 1) // 2
            else:
                fields_per_col = total_fields
            
            for i, field in enumerate(fields):
                if use_two_columns and total_fields > 4:
                    # Two column layout
                    col = 0 if i < fields_per_col else 2
                    row = i if i < fields_per_col else i - fields_per_col
                else:
                    # Single column layout
                    col = 0
                    row = i
                
                self._create_field_item(field, row, col, protocol_name)
                
                # Restore user input if field was modified
                if field.name in saved_values and field.name in self._current_widgets:
                    widget = self._current_widgets[field.name]
                    if hasattr(widget, 'set'):
                        widget.set(saved_values[field.name])
        finally:
            self._is_updating = False
    
    def _create_field_item(self, field: FieldInfo, row: int, col: int, 
                          protocol_name: str) -> None:
        """Create a single field item at specified position."""
        # Field label
        label_text = field.name
        if field.auto_calculated:
            label_text += ' (自动)'
        
        label = ttk.Label(self._fields_frame, text=f'{label_text}:', width=12, anchor='e')
        label.grid(row=row, column=col, sticky='e', padx=(5, 2), pady=3)
        
        # Create appropriate widget
        widget_kwargs = {'width': 25}
        
        if field.field_type in ['short', 'byte', 'int']:
            widget_kwargs['min_val'] = field.min_value
            widget_kwargs['max_val'] = field.max_value
            widget_kwargs['auto'] = field.auto_calculated
        elif field.field_type == 'flags':
            # TCP flags: SYN, ACK, PSH, RST, FIN, URG
            widget_kwargs['flags'] = [
                ('S', 'SYN'), ('A', 'ACK'), ('P', 'PSH'),
                ('R', 'RST'), ('F', 'FIN'), ('U', 'URG')
            ]
        elif field.field_type in ['short_enum', 'byte_enum']:
            widget_kwargs['choices'] = field.choices or []
        
        # Create widget
        widget = create_field_widget(field.field_type, self._fields_frame, **widget_kwargs)
        widget.grid(row=row, column=col + 1, sticky='w', padx=(2, 15), pady=3)
        
        # Set default value
        default_value = self._get_default_value(protocol_name, field)
        if hasattr(widget, 'set'):
            widget.set(str(default_value) if default_value is not None else '')
        
        # Store widget reference
        self._current_widgets[field.name] = widget
    
    def _on_parent_resize(self, fields, protocol_name, new_width):
        """Handle parent resize with debouncing."""
        self._resize_after_id = None
        # Only re-layout if width changed significantly (>50px)
        if abs(new_width - self._last_width) > 50:
            self._last_width = new_width
            self._create_responsive_fields(fields, protocol_name)
    
    def _get_default_value(self, protocol_name: str, field: FieldInfo) -> Any:
        """Get default value for a field."""
        # 1. Check user preferences
        if protocol_name in self.user_defaults:
            if field.name in self.user_defaults[protocol_name]:
                return self.user_defaults[protocol_name][field.name]
        
        # 2. Use Scapy default
        return field.default
    
    def collect_values(self) -> Dict[str, Any]:
        """
        Collect all field values from current widgets.
        
        Returns:
            Dictionary mapping field names to their values
        """
        values = {}
        mapping = self.FIELD_NAME_MAPPING.get(self._current_protocol, {})
        
        for field_name, widget in self._current_widgets.items():
            if hasattr(widget, 'get'):
                val = widget.get()
                # Map field name if needed (if mapping is empty, use original name)
                mapped_name = mapping.get(field_name, field_name)
                # Skip empty auto-calculated fields
                if val or not self._is_auto_calculated(mapped_name):
                    values[mapped_name] = val
        return values
    
    def _is_auto_calculated(self, field_name: str) -> bool:
        """Check if a field is auto-calculated."""
        # This is a simplified check, ideally we'd track which protocol we're configuring
        return False
    
    def reset_to_defaults(self, protocol_name: str):
        """Reset all fields to their default values."""
        fields = self.adapter.get_protocol_fields(protocol_name)
        
        for field in fields:
            if field.name in self._current_widgets:
                widget = self._current_widgets[field.name]
                default_value = field.default
                if hasattr(widget, 'set'):
                    widget.set(str(default_value) if default_value is not None else '')
    
    def save_user_preferences(self, protocol_name: str, values: Dict[str, Any]):
        """Save current values as user preferences."""
        if protocol_name not in self.user_defaults:
            self.user_defaults[protocol_name] = {}
        
        self.user_defaults[protocol_name].update(values)
        self._save_user_defaults()
    
    def get_auto_calculated_fields(self, protocol_name: str) -> List[str]:
        """Get list of auto-calculated field names for a protocol."""
        return self.adapter.get_auto_calculated_fields(protocol_name)
