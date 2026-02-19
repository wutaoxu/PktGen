"""Field widget collection for protocol configuration."""

import re
import tkinter as tk
from tkinter import ttk
from typing import Any, Callable, Dict, List, Optional, Tuple


class ValidatedEntry(ttk.Frame):
    """Base class for validated entry widgets."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent)
        self._validators: List[Callable[[str], Tuple[bool, str]]] = []
        self._error_var = tk.StringVar()

        # Create entry
        self.entry = ttk.Entry(self, **kwargs)
        self.entry.pack(fill="x", expand=True)

        # Error label
        self.error_label = ttk.Label(
            self, textvariable=self._error_var, foreground="red", font=("Microsoft YaHei", 8)
        )
        self.error_label.pack(fill="x")

        # Bind validation
        self.entry.bind("<FocusOut>", self._validate)
        self.entry.bind("<KeyRelease>", self._on_key_release)

    def add_validator(self, validator: Callable[[str], Tuple[bool, str]]):
        """Add a validation function."""
        self._validators.append(validator)

    def _validate(self, event=None):
        """Run all validators."""
        value = self.entry.get()
        for validator in self._validators:
            is_valid, error_msg = validator(value)
            if not is_valid:
                self._error_var.set(error_msg)
                return False
        self._error_var.set("")
        return True

    def _on_key_release(self, event):
        """Clear error on key release."""
        self._error_var.set("")

    def get(self) -> str:
        return self.entry.get()

    def set(self, value: str):
        self.entry.delete(0, tk.END)
        self.entry.insert(0, value)

    def configure(self, **kwargs):
        """Configure the entry widget."""
        self.entry.configure(**kwargs)


class IPEntryWidget(ValidatedEntry):
    """IP address entry with format validation."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.add_validator(self._validate_ip)

    def _validate_ip(self, value: str) -> Tuple[bool, str]:
        """Validate IP address format."""
        if not value:
            return True, ""

        pattern = r"^(\d{1,3}\.){3}\d{1,3}$"
        if not re.match(pattern, value):
            return False, "格式错误 (xxx.xxx.xxx.xxx)"

        # Check each octet
        octets = value.split(".")
        for octet in octets:
            if int(octet) > 255:
                return False, "每段必须在0-255之间"

        return True, ""


class MACEntryWidget(ValidatedEntry):
    """MAC address entry with format validation."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.add_validator(self._validate_mac)

    def _validate_mac(self, value: str) -> Tuple[bool, str]:
        """Validate MAC address format."""
        if not value:
            return True, ""

        # Support aa:bb:cc:dd:ee:ff or aa-bb-cc-dd-ee-ff
        pattern = r"^([0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}$"
        if not re.match(pattern, value):
            return False, "格式错误 (aa:bb:cc:dd:ee:ff)"

        return True, ""


class NumberEntryWidget(ttk.Frame):
    """Number entry with range validation and auto-calculate checkbox."""

    def __init__(
        self,
        parent,
        min_val: Optional[int] = None,
        max_val: Optional[int] = None,
        auto: bool = False,
        **kwargs,
    ):
        super().__init__(parent)
        self.min_val = min_val
        self.max_val = max_val
        self.auto_var = tk.BooleanVar(value=auto)

        # Entry
        self.entry = ttk.Entry(self, **kwargs)
        self.entry.pack(side="left", fill="x", expand=True)

        # Auto calculate checkbox
        if auto:
            self.auto_cb = ttk.Checkbutton(
                self, text="自动", variable=self.auto_var, command=self._on_auto_toggle
            )
            self.auto_cb.pack(side="left", padx=(5, 0))
            self._on_auto_toggle()

    def _on_auto_toggle(self):
        """Toggle entry state based on auto checkbox."""
        if self.auto_var.get():
            self.entry.configure(state="disabled")
        else:
            self.entry.configure(state="normal")

    def get(self) -> str:
        if self.auto_var.get():
            return ""  # Auto calculated
        return self.entry.get()

    def set(self, value: str):
        self.entry.delete(0, tk.END)
        self.entry.insert(0, value)


class FlagsWidget(ttk.Frame):
    """Flags field with checkboxes."""

    def __init__(self, parent, flags: List[Tuple[str, str]], **kwargs):
        """
        Args:
            flags: List of (flag_char, flag_name) tuples
                   e.g., [('S', 'SYN'), ('A', 'ACK'), ...]
        """
        super().__init__(parent)
        self.flags = flags
        self.flag_vars: Dict[str, tk.BooleanVar] = {}

        for flag_char, flag_name in flags:
            var = tk.BooleanVar(value=False)
            self.flag_vars[flag_char] = var
            cb = ttk.Checkbutton(self, text=f"{flag_name} ({flag_char})", variable=var)
            cb.pack(side="left", padx=(0, 10))

    def get(self) -> str:
        """Return flags as string (e.g., 'SA' for SYN+ACK)."""
        result = ""
        for flag_char, var in self.flag_vars.items():
            if var.get():
                result += flag_char
        return result

    def set(self, value: str):
        """Set flags from string."""
        for flag_char, var in self.flag_vars.items():
            var.set(flag_char in value)


class EnumWidget(ttk.Combobox):
    """Enum field with dropdown choices, allowing custom values."""

    def __init__(self, parent, choices: List[Tuple[int, str]], **kwargs):
        """
        Args:
            choices: List of (value, description) tuples
        """
        self.choices = choices
        self.value_map = {desc: val for val, desc in choices}
        self.reverse_map = {str(val): desc for val, desc in choices}

        values = [desc for _, desc in choices]
        # Allow custom values by not setting state="readonly"
        super().__init__(parent, values=values, **kwargs)

    def get(self) -> str:
        """Return the actual value, not the description.
        
        Handles both predefined choices and custom numeric values.
        """
        desc = super().get()
        
        # Check if it's a predefined choice
        if desc in self.value_map:
            return str(self.value_map[desc])
        
        # Check if it's a custom numeric value
        try:
            int(desc)
            return desc  # Return as-is if it's a valid number
        except ValueError:
            pass
        
        # Check if it looks like "port (service)" format
        try:
            port_str = desc.split()[0]
            int(port_str)
            return port_str
        except (ValueError, IndexError):
            pass
        
        return "0"

    def set(self, value: str):
        """Set by actual value."""
        # Try to find in choices first
        if value in self.reverse_map:
            super().set(self.reverse_map[value])
            return
        
        # Set as custom numeric value
        try:
            int(value)
            super().set(value)
        except ValueError:
            super().set("")


class HexEntryWidget(ttk.Frame):
    """Hexadecimal number entry with auto-calculate checkbox."""

    def __init__(self, parent, auto: bool = False, **kwargs):
        super().__init__(parent)
        self.auto_var = tk.BooleanVar(value=auto)

        # Entry
        self.entry = ttk.Entry(self, **kwargs)
        self.entry.pack(side="left", fill="x", expand=True)

        # Auto calculate checkbox
        if auto:
            self.auto_cb = ttk.Checkbutton(
                self, text="自动", variable=self.auto_var, command=self._on_auto_toggle
            )
            self.auto_cb.pack(side="left", padx=(5, 0))
            self._on_auto_toggle()

    def _on_auto_toggle(self):
        """Toggle entry state based on auto checkbox."""
        if self.auto_var.get():
            self.entry.configure(state="disabled")
        else:
            self.entry.configure(state="normal")

    def get(self) -> str:
        if self.auto_var.get():
            return ""  # Auto calculated
        return self.entry.get()

    def set(self, value: str):
        self.entry.delete(0, tk.END)
        self.entry.insert(0, value)

    def _validate_hex(self, value: str) -> Tuple[bool, str]:
        """Validate hex format."""
        if not value:
            return True, ""

        # Support 0x prefix or plain hex
        clean_val = value.replace("0x", "").replace("0X", "")
        try:
            int(clean_val, 16)
            return True, ""
        except ValueError:
            return False, "无效的十六进制数"


class StringEntryWidget(ttk.Entry):
    """Simple string entry."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)

    def get(self) -> str:
        return super().get()

    def set(self, value: str):
        self.delete(0, tk.END)
        self.insert(0, value)


# Widget factory mapping
WIDGET_FACTORY = {
    "ip": IPEntryWidget,
    "mac": MACEntryWidget,
    "short": NumberEntryWidget,
    "short_enum": EnumWidget,
    "byte": NumberEntryWidget,
    "byte_enum": EnumWidget,
    "int": NumberEntryWidget,
    "hex_short": HexEntryWidget,
    "hex_byte": HexEntryWidget,
    "flags": FlagsWidget,
    "string": StringEntryWidget,
    "string_fixed": StringEntryWidget,
    "string_len": StringEntryWidget,
}


def create_field_widget(field_type: str, parent, **kwargs):
    """Factory function to create appropriate widget for field type."""
    widget_class = WIDGET_FACTORY.get(field_type, StringEntryWidget)
    return widget_class(parent, **kwargs)
