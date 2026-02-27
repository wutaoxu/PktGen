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
        "Dot1Q": "L2-DataLink",
        "Dot1AD": "L2-DataLink",
        "EAPOL": "L2-DataLink",
        "EAP": "L2-DataLink",
        "PPP": "L2-DataLink",
        "PPPoE": "L2-DataLink",
        "L2TP": "L2-DataLink",
        "FDDI": "L2-DataLink",
        "CookLinux": "L2-DataLink",
        # Layer 3 - Network
        "IP": "L3-Network",
        "IPv6": "L3-Network",
        "ICMP": "L3-Network",
        "ICMPv6": "L3-Network",
        "IGMP": "L3-Network",
        "IGMPv3": "L3-Network",
        "GRE": "L3-Network",
        "IPsec": "L3-Network",
        "AH": "L3-Network",
        "ESP": "L3-Network",
        "OSPF": "L3-Network",
        "OSPF_Hdr": "L3-Network",
        "OSPF_Hello": "L3-Network",
        "OSPF_LSA_Hdr": "L3-Network",
        "BGP": "L3-Network",
        "RIP": "L3-Network",
        "ISAKMP": "L3-Network",
        "VRRP": "L3-Network",
        "HSRP": "L3-Network",
        # Layer 4 - Transport
        "TCP": "L4-Transport",
        "UDP": "L4-Transport",
        "SCTP": "L4-Transport",
        "DCCP": "L4-Transport",
        # Layer 5-7 - Application/DNS/DHCP
        "DNS": "L5-App-DNS",
        "DNSQR": "L5-App-DNS",
        "DNSRR": "L5-App-DNS",
        "DHCP": "L5-App-DNS",
        "BOOTP": "L5-App-DNS",
        # Layer 5-7 - Application/Network Mgmt
        "SNMP": "L5-App-Mgmt",
        "SNMPget": "L5-App-Mgmt",
        "SNMPnext": "L5-App-Mgmt",
        "SNMPset": "L5-App-Mgmt",
        "SNMPvarbind": "L5-App-Mgmt",
        "NTP": "L5-App-Mgmt",
        "NTPHeader": "L5-App-Mgmt",
        # Layer 5-7 - Application/File Transfer
        "FTP": "L5-App-File",
        "TFTP": "L5-App-File",
        "SMB": "L5-App-File",
        "SMBNegociate": "L5-App-File",
        # Layer 5-7 - Application/Remote
        "SSH": "L5-App-Remote",
        "Telnet": "L5-App-Remote",
        "RDP": "L5-App-Remote",
        "VNC": "L5-App-Remote",
        # Layer 5-7 - Application/Mail
        "SMTP": "L5-App-Mail",
        "SMTPData": "L5-App-Mail",
        "POP3": "L5-App-Mail",
        "IMAP4": "L5-App-Mail",
        # Layer 5-7 - Application/Web
        "HTTP": "L5-App-Web",
        "HTTPRequest": "L5-App-Web",
        "HTTPResponse": "L5-App-Web",
        # Layer 5-7 - Application/Auth
        "Kerberos": "L5-App-Auth",
        "LDAP": "L5-App-Auth",
        "LDAP_Search": "L5-App-Auth",
        # Layer 5-7 - Application/Voice
        "SIP": "L5-App-Voice",
        "SDP": "L5-App-Voice",
        "RTP": "L5-App-Voice",
        "RTCP": "L5-App-Voice",
        # Layer 5-7 - Application/Database
        "MySQL": "L5-App-DB",
        "TDS": "L5-App-DB",
        "Postgres": "L5-App-DB",
        # Layer 5-7 - Application/Tunnel
        "VXLAN": "L5-App-Tunnel",
        "Geneve": "L5-App-Tunnel",
        "GTP": "L5-App-Tunnel",
        "GTPv2": "L5-App-Tunnel",
        # Layer 5-7 - Application/Industrial
        "ModbusTCP": "L5-App-Industrial",
        "ModbusADU": "L5-App-Industrial",
        "ModbusPDU": "L5-App-Industrial",
        # Layer 5-7 - Application/Other
        "NetBIOS": "L5-App-NetBIOS",
        "NetBIOS_DS": "L5-App-NetBIOS",
        "NetBIOS_SS": "L5-App-NetBIOS",
        "LLMNR": "L5-App-Other",
        "MDNS": "L5-App-Other",
        "SSDP": "L5-App-Other",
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

        # Setup global click handler to close dropdown when clicking outside
        self._setup_global_click_handler()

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
        self.search_entry.insert(0, "🔍 Search protocols...")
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

        # Treeview for protocols
        self.tree = ttk.Treeview(
            self.dropdown_frame,
            show="tree",
            height=15,
        )
        self.tree.pack(side="left", fill="both", expand=True)

        # Scrollbar
        scrollbar = ttk.Scrollbar(
            self.dropdown_frame,
            orient="vertical",
            command=self.tree.yview,
        )
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Bind selection
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)
        self.tree.bind("<Double-1>", self._on_tree_double_click)

    def _load_recent_protocols(self):
        """Load recent protocols from file."""
        try:
            filepath = os.path.join(self.config_dir, "recent_protocols.json")
            if os.path.exists(filepath):
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.recent_protocols = data.get("protocols", [])[:10]
        except Exception:
            self.recent_protocols = []

    def _save_recent_protocols(self):
        """Save recent protocols to file."""
        try:
            os.makedirs(self.config_dir, exist_ok=True)
            filepath = os.path.join(self.config_dir, "recent_protocols.json")
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump({"protocols": self.recent_protocols}, f)
        except Exception:
            pass

    def _get_protocols_by_layer(self) -> Dict[str, Dict[str, str]]:
        """Get all available protocols organized by OSI layer.

        Returns:
            Dictionary mapping layer names to protocol dictionaries.
        """
        # Define layer order and names
        layer_names = {
            "L2-DataLink": "Layer 2 - Data Link",
            "L3-Network": "Layer 3 - Network",
            "L4-Transport": "Layer 4 - Transport",
            "L5-App-DNS": "Layer 5-7 - DNS/DHCP",
            "L5-App-Mgmt": "Layer 5-7 - Network Management",
            "L5-App-File": "Layer 5-7 - File Transfer",
            "L5-App-Remote": "Layer 5-7 - Remote Access",
            "L5-App-Mail": "Layer 5-7 - Mail",
            "L5-App-Web": "Layer 5-7 - Web",
            "L5-App-Auth": "Layer 5-7 - Authentication",
            "L5-App-Voice": "Layer 5-7 - Voice/Video",
            "L5-App-DB": "Layer 5-7 - Database",
            "L5-App-Tunnel": "Layer 5-7 - Tunnel/VPN",
            "L5-App-Industrial": "Layer 5-7 - Industrial",
            "L5-App-NetBIOS": "Layer 5-7 - NetBIOS",
            "L5-App-Other": "Layer 5-7 - Other",
            "Other": "Other",
        }
        
        protocols_by_layer: Dict[str, Dict[str, str]] = {k: {} for k in layer_names.keys()}

        available_protocols = self.adapter.get_available_protocols()

        for protocol_name in available_protocols:
            layer = self.PROTOCOL_LAYERS.get(protocol_name, "Other")
            display_name = layer_names.get(layer, layer)
            # Get field count as description
            fields = self.adapter.get_protocol_fields(protocol_name)
            desc = f"{len(fields)} fields"
            protocols_by_layer[layer][protocol_name] = desc

        # Remove empty layers and map to display names
        result = {}
        for layer_key, protocols in protocols_by_layer.items():
            if protocols:
                display_name = layer_names.get(layer_key, layer_key)
                result[display_name] = protocols
        
        return result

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

    def _set_view_mode(self, mode: str):
        """Switch between hierarchical and flat view."""
        self.view_mode = mode
        self._populate_protocol_list()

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
        if self.search_entry.get() == "🔍 Search protocols...":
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
            if text == "🔍 Search protocols...":
                text = ""
            self._populate_protocol_list(text)

    def _on_search_key(self, event):
        """Handle key release in search entry."""
        if event.keysym == "Escape":
            self.hide_dropdown()
        elif event.keysym in ["Return", "KP_Enter"]:
            self._select_first_match()

    def _on_search_return(self, event):
        """Handle return key in search entry."""
        self._select_first_match()

    def _select_first_match(self):
        """Select the first matching protocol."""
        if self.protocol_list:
            _, protocol_name = self.protocol_list[0]
            self._select_protocol(protocol_name)
            self.hide_dropdown()

    def _on_tree_select(self, event=None):
        """Handle treeview selection."""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            protocol_name = item.get("values", [None])[0]
            if protocol_name:
                self._select_protocol(protocol_name)

    def _on_tree_double_click(self, event=None):
        """Handle double-click on treeview item."""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            protocol_name = item.get("values", [None])[0]
            if protocol_name:
                self._select_protocol(protocol_name)
                self.hide_dropdown()

    def _select_protocol(self, protocol_name: str):
        """Handle protocol selection."""
        # Update recent protocols
        if protocol_name in self.recent_protocols:
            self.recent_protocols.remove(protocol_name)
        self.recent_protocols.insert(0, protocol_name)
        self.recent_protocols = self.recent_protocols[:10]
        self._save_recent_protocols()

        # Update search entry
        self.search_var.set(protocol_name)

        # Call callback
        self.on_select_callback(protocol_name)

    def add_to_recent(self, protocol_name: str):
        """Add a protocol to recent list."""
        if protocol_name in self.recent_protocols:
            self.recent_protocols.remove(protocol_name)
        self.recent_protocols.insert(0, protocol_name)
        self.recent_protocols = self.recent_protocols[:10]
        self._save_recent_protocols()

    def get_recent_protocols(self) -> List[str]:
        """Get list of recent protocols."""
        return self.recent_protocols.copy()

    def select_protocol(self, protocol_name: str):
        """Select a protocol by name."""
        self.search_var.set(protocol_name)
        self.on_select_callback(protocol_name)

    def clear(self):
        """Clear the selection."""
        self.search_var.set("")
        self.tree.selection_remove(self.tree.selection())

    def focus_search(self):
        """Focus the search entry."""
        self.search_entry.focus_set()
        self.search_entry.select_range(0, tk.END)

    def _setup_global_click_handler(self):
        """Setup global click handler to close dropdown and manage focus."""
        def on_global_click(event):
            """Handle clicks outside the dropdown."""
            # Get click coordinates
            x, y = event.x_root, event.y_root
            
            # Check if click is within search entry or dropdown
            in_search = self._is_click_inside(x, y, self.search_entry)
            in_dropdown = self._is_click_inside(x, y, self.dropdown_frame) if self.dropdown_visible else False
            
            if in_search or in_dropdown:
                # Click inside, do nothing
                return
            
            # Click is outside
            # Hide dropdown if visible
            if self.dropdown_visible:
                self.hide_dropdown()
            
            # Remove focus from search entry if it has focus
            try:
                if self.focus_get() == self.search_entry:
                    self.master.focus_set()
            except tk.TclError:
                pass
        
        # Bind to root window using add="+" to avoid overriding existing handlers
        try:
            self.winfo_toplevel().bind("<Button-1>", on_global_click, add="+")
        except tk.TclError:
            # Window might not be ready, ignore
            pass

    def _is_click_inside(self, x: int, y: int, widget: tk.Widget) -> bool:
        """Check if coordinates are inside widget bounds.
        
        Args:
            x: Screen x coordinate
            y: Screen y coordinate
            widget: Widget to check
            
        Returns:
            True if coordinates are inside widget
        """
        try:
            widget_x = widget.winfo_rootx()
            widget_y = widget.winfo_rooty()
            widget_width = widget.winfo_width()
            widget_height = widget.winfo_height()
            
            return (widget_x <= x <= widget_x + widget_width and
                    widget_y <= y <= widget_y + widget_height)
        except tk.TclError:
            return False
