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
    
    def __init__(self, config_dir: str = 'src/config'):
        self.adapter = ScapyProtocolAdapter()
        self.config_dir = config_dir
        self.user_defaults = self._load_user_defaults()
        self._current_widgets: Dict[str, Any] = {}
    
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
        
        # Create fields
        fields_frame = ttk.Frame(container)
        fields_frame.pack(fill='both', expand=True)
        
        for i, field in enumerate(fields):
            self._create_field_row(fields_frame, field, i, protocol_name)
        
        return self._current_widgets
    
    def _create_field_row(self, parent: tk.Widget, field: FieldInfo, 
                         row: int, protocol_name: str) -> None:
        """Create a single field row."""
        # Field label
        label_text = field.name
        if field.auto_calculated:
            label_text += ' (自动)'
        
        label = ttk.Label(parent, text=f'{label_text}:', width=15, anchor='e')
        label.grid(row=row, column=0, sticky='e', padx=5, pady=3)
        
        # Create appropriate widget
        widget_kwargs = {'width': 30}
        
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
        widget = create_field_widget(field.field_type, parent, **widget_kwargs)
        widget.grid(row=row, column=1, sticky='ew', padx=5, pady=3)
        
        # Set default value
        default_value = self._get_default_value(protocol_name, field)
        if hasattr(widget, 'set'):
            widget.set(str(default_value) if default_value is not None else '')
        
        # Store widget reference
        self._current_widgets[field.name] = widget
        
        # Add description tooltip (if we had tooltip support)
        # For now, just add description as a small label
        if field.description:
            desc_label = ttk.Label(
                parent,
                text=field.description,
                font=('Microsoft YaHei', 8),
                foreground='gray'
            )
            desc_label.grid(row=row, column=2, sticky='w', padx=5)
    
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
        for field_name, widget in self._current_widgets.items():
            if hasattr(widget, 'get'):
                val = widget.get()
                # Skip empty auto-calculated fields
                if val or not self._is_auto_calculated(field_name):
                    values[field_name] = val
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
