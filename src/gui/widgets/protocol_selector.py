"""Protocol selector with search and recent protocols support."""

import json
import os
import tkinter as tk
from tkinter import ttk
from typing import Callable, Dict, List, Optional

from src.core.protocol.scapy_adapter import ScapyProtocolAdapter


class ProtocolSelector(ttk.Frame):
    """
    Protocol selection component with search, recent protocols, and view modes.
    Automatically discovers all available Scapy protocols.

    Layout:
        [Search Entry] [View Toggle Buttons]
        [Recent Protocols Bar]
        [Protocol List (Treeview)]
    """

    # Protocol to OSI layer mapping for categorization
    PROTOCOL_LAYERS = {
        # Layer 2 - Data Link
        "Ether": "L2-DataLink",
        "Dot3": "L2-DataLink",
        "Dot11": "L2-DataLink",
        "ARP": "L2-DataLink",
        "LLC": "L2-DataLink",
        "STP": "L2-DataLink",
        # Layer 3 - Network
        "IP": "L3-Network",
        "IPv6": "L3-Network",
        "ICMP": "L3-Network",
        "ICMPv6": "L3-Network",
        "IGMP": "L3-Network",
        "GRE": "L3-Network",
        "IPsec": "L3-Network",
        # Layer 4 - Transport
        "TCP": "L4-Transport",
        "UDP": "L4-Transport",
        "SCTP": "L4-Transport",
        "DCCP": "L4-Transport",
        # Layer 5-7 - Application/Tunnel
        "VXLAN": "L5-7-App",
        "DHCP": "L5-7-App",
        "DNS": "L5-7-App",
        "HTTP": "L5-7-App",
        "HTTPRequest": "L5-7-App",
        "HTTPResponse": "L5-7-App",
        "FTP": "L5-7-App",
        "SSH": "L5-7-App",
        "Telnet": "L5-7-App",
        "SNMP": "L5-7-App",
        "NTP": "L5-7-App",
        "BOOTP": "L5-7-App",
        "TFTP": "L5-7-App",
        "SIP": "L5-7-App",
        "RTP": "L5-7-App",
        "RTCP": "L5-7-App",
        "TLS": "L5-7-App",
        "SSL": "L5-7-App",
    }

    def __init__(
        self,
        parent,
        on_select_callback: Callable[[str], None],
        config_dir: str = "src/config",
    ):
        super().__init__(parent)
        self.on_select_callback = on_select_callback
        self.config_dir = config_dir
        self.adapter = ScapyProtocolAdapter()

        # State
        self.view_mode = "hierarchical"  # 'hierarchical' or 'flat'
        self.dropdown_visible = False
        self.protocol_list: List[tuple] = []  # [(layer, protocol_name), ...]
        self.recent_protocols: List[str] = []

        # Load recent protocols
        self._load_recent_protocols()

        # Build UI
        self._create_ui()
        self._populate_protocol_list()

    def _create_ui(self):
        """Create the UI components."""
        # Top row: Search + View Toggle
        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", padx=5, pady=5)

        # Search entry
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self._on_search_change())
        self.search_entry = ttk.Entry(
            top_frame, textvariable=self.search_var, font=("Microsoft YaHei", 10)
        )
        self.search_entry.pack(side="left", fill="x", expand=True)
        self.search_entry.insert(0, "🔍 搜索协议...")
        self.search_entry.bind("<FocusIn>", self._on_search_focus)
        self.search_entry.bind("<FocusOut>", self._on_search_focus_out)
        self.search_entry.bind("<KeyRelease>", self._on_search_key)
        self.search_entry.bind("<Return>", self._on_search_return)

        # View toggle buttons (right side)
        btn_frame = ttk.Frame(top_frame)
        btn_frame.pack(side="right", padx=(5, 0))

        self.hier_btn = ttk.Button(
            btn_frame, text="📋", width=3, command=lambda: self._set_view_mode("hierarchical")
        )
        self.hier_btn.pack(side="left")

        self.flat_btn = ttk.Button(
            btn_frame, text="📄", width=3, command=lambda: self._set_view_mode("flat")
        )
        self.flat_btn.pack(side="left", padx=(2, 0))

        # Dropdown frame (initially hidden)
        self.dropdown_frame = ttk.Frame(self, relief="solid", borderwidth=1)
        # Not packed initially

        # Recent protocols bar
        self.recent_frame = ttk.Frame(self.dropdown_frame)
        self.recent_frame.pack(fill="x", padx=5, pady=5)

        ttk.Label(self.recent_frame, text="最近使用:").pack(side="left")
        self.recent_buttons: List[ttk.Button] = []
        self._update_recent_buttons()

        # Separator
        ttk.Separator(self.dropdown_frame, orient="horizontal").pack(fill="x", padx=5, pady=5)

        # Protocol list (Treeview) with fixed max height
        list_frame = ttk.Frame(self.dropdown_frame)
        list_frame.pack(fill="both", expand=True, padx=5, pady=5)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        list_frame.rowconfigure(1, weight=0)

        self.tree = ttk.Treeview(list_frame, show="tree", selectmode="browse", height=12)
        self.tree.grid(row=0, column=0, sticky="nsew")

        # Treeview Scrollbar
        tree_scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        tree_scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=tree_scrollbar.set)

        # Bind tree selection
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)
        self.tree.bind("<Button-1>", self._on_tree_click)

    def _load_recent_protocols(self):
        """Load recently used protocols from file."""
        recent_file = os.path.join(self.config_dir, "recent_protocols.json")
        if os.path.exists(recent_file):
            try:
                with open(recent_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.recent_protocols = [p["name"] for p in data.get("protocols", [])[:10]]
            except (json.JSONDecodeError, KeyError):
                self.recent_protocols = []

    def _save_recent_protocols(self):
        """Save recently used protocols to file."""
        recent_file = os.path.join(self.config_dir, "recent_protocols.json")
        os.makedirs(self.config_dir, exist_ok=True)

        protocols_data = []
        for name in self.recent_protocols[:10]:
            protocols_data.append(
                {"name": name, "last_used": "", "use_count": 1}  # Could add timestamp
            )

        with open(recent_file, "w", encoding="utf-8") as f:
            json.dump({"protocols": protocols_data}, f, indent=2)

    def _update_recent_buttons(self):
        """Update the recent protocol buttons."""
        # Clear old buttons
        for btn in self.recent_buttons:
            btn.destroy()
        self.recent_buttons.clear()

        # Create new buttons (top 3)
        for protocol_name in self.recent_protocols[:3]:
            btn = ttk.Button(
                self.recent_frame,
                text=protocol_name,
                command=lambda p=protocol_name: self._select_protocol(p),
            )
            btn.pack(side="left", padx=(5, 0))
            self.recent_buttons.append(btn)

    def add_to_recent(self, protocol_name: str):
        """Add a protocol to recent list."""
        # Remove if exists (to move to front)
        if protocol_name in self.recent_protocols:
            self.recent_protocols.remove(protocol_name)

        # Add to front
        self.recent_protocols.insert(0, protocol_name)

        # Keep only top 10
        self.recent_protocols = self.recent_protocols[:10]

        # Save and update UI
        self._save_recent_protocols()
        self._update_recent_buttons()

    def _set_view_mode(self, mode: str):
        """Switch between hierarchical and flat view."""
        self.view_mode = mode
        self._populate_protocol_list()

    def _get_protocols_by_layer(self) -> Dict[str, Dict[str, str]]:
        """Get all available protocols organized by OSI layer.

        Returns:
            Dictionary mapping layer names to protocol dictionaries.
        """
        protocols_by_layer: Dict[str, Dict[str, str]] = {
            "L2-DataLink": {},
            "L3-Network": {},
            "L4-Transport": {},
            "L5-7-App": {},
            "Other": {},
        }

        available_protocols = self.adapter.get_available_protocols()

        for protocol_name in available_protocols:
            layer = self.PROTOCOL_LAYERS.get(protocol_name, "Other")
            # Get field count as description
            fields = self.adapter.get_protocol_fields(protocol_name)
            desc = f"{len(fields)} 个字段"
            protocols_by_layer[layer][protocol_name] = desc

        # Remove empty layers
        return {k: v for k, v in protocols_by_layer.items() if v}

    def _populate_protocol_list(self, filter_text: str = ""):
        """Populate the treeview with protocols."""
        # Clear existing
        for item in self.tree.get_children():
            self.tree.delete(item)

        self.protocol_list.clear()
        filter_lower = filter_text.lower()

        # Get protocols organized by layer
        protocols_by_layer = self._get_protocols_by_layer()

        if self.view_mode == "hierarchical":
            # Hierarchical view by layer
            for layer_name, protocols in protocols_by_layer.items():
                # Filter protocols in this layer
                matching = [
                    (name, desc)
                    for name, desc in protocols.items()
                    if not filter_text or filter_lower in name.lower()
                ]

                if matching:
                    # Create layer node
                    layer_node = self.tree.insert(
                        "", "end", text=f"▼ {layer_name}", open=True, tags=("layer",)
                    )

                    # Add protocols
                    for protocol_name, description in matching:
                        self.tree.insert(
                            layer_node,
                            "end",
                            text=f"    {protocol_name}",
                            values=(protocol_name,),
                            tags=("protocol",),
                        )
                        self.protocol_list.append((layer_name, protocol_name))
        else:
            # Flat view - all protocols in one list
            for layer_name, protocols in protocols_by_layer.items():
                for protocol_name, description in protocols.items():
                    if not filter_text or filter_lower in protocol_name.lower():
                        self.tree.insert(
                            "",
                            "end",
                            text=f"{protocol_name} ({layer_name})",
                            values=(protocol_name,),
                            tags=("protocol",),
                        )
                        self.protocol_list.append((layer_name, protocol_name))

        # Configure tags
        self.tree.tag_configure("layer", font=("Microsoft YaHei", 10, "bold"))
        self.tree.tag_configure("protocol", font=("Microsoft YaHei", 10))

    def show_dropdown(self):
        """Show the dropdown list."""
        if not self.dropdown_visible:
            self.dropdown_frame.pack(fill="both", expand=True, padx=5)
            self.dropdown_visible = True
            self._populate_protocol_list(self.search_var.get())

    def hide_dropdown(self):
        """Hide the dropdown list."""
        if self.dropdown_visible:
            self.dropdown_frame.pack_forget()
            self.dropdown_visible = False

    def _on_search_focus(self, event=None):
        """Handle search entry focus - show dropdown."""
        if self.search_entry.get() == "🔍 搜索协议...":
            self.search_entry.delete(0, tk.END)
        self.show_dropdown()

    def _on_search_focus_out(self, event=None):
        """Handle search entry focus out - hide dropdown after delay."""
        # Small delay to allow clicking on dropdown items
        self.after(200, self._check_focus_and_hide)

    def _check_focus_and_hide(self):
        """Check if focus is still in dropdown, hide if not."""
        focused = self.focus_get()
        if focused not in [self.search_entry, self.tree]:
            if not str(focused).startswith(str(self.dropdown_frame)):
                self.hide_dropdown()

    def _on_search_change(self):
        """Handle search text change."""
        if self.dropdown_visible:
            text = self.search_var.get()
            if text == "🔍 搜索协议...":
                text = ""
            self._populate_protocol_list(text)

    def _on_search_key(self, event):
        """Handle key release in search entry."""
        if event.keysym == "Escape":
            self.hide_dropdown()
        elif event.keysym == "Down":
            # Move focus to tree
            if self.dropdown_visible:
                self.tree.focus_set()
                # Select first item
                children = self.tree.get_children()
                if children:
                    self.tree.selection_set(children[0])

    def _on_search_return(self, event):
        """Handle return key in search entry."""
        # If there's a filter and only one match, select it
        text = self.search_var.get()
        if text and text != "🔍 搜索协议...":
            matches = [p for p in self.protocol_list if text.lower() in p[1].lower()]
            if len(matches) == 1:
                self._select_protocol(matches[0][1])

    def _on_tree_select(self, event=None):
        """Handle tree item selection."""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item.get("values", [])
            if values:
                protocol_name = values[0]
                self._select_protocol(protocol_name)

    def _on_tree_click(self, event):
        """Handle tree click - prevent selecting layer headers."""
        region = self.tree.identify_region(event.x, event.y)
        if region == "cell":
            item = self.tree.identify_row(event.y)
            tags = self.tree.item(item, "tags")
            if "layer" in tags:
                # Toggle layer expand/collapse
                self.tree.item(item, open=not self.tree.item(item, "open"))
                return "break"  # Prevent selection

    def _select_protocol(self, protocol_name: str):
        """Select a protocol and notify callback."""
        # Add to recent
        self.add_to_recent(protocol_name)

        # Clear search
        self.search_var.set("")
        self.search_entry.insert(0, "🔍 搜索协议...")

        # Hide dropdown
        self.hide_dropdown()

        # Notify callback
        self.on_select_callback(protocol_name)

    def focus_search(self):
        """Focus the search entry (for keyboard shortcut)."""
        self.search_entry.focus_set()
        self.search_entry.select_range(0, tk.END)
