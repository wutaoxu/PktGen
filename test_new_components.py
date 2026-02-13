"""Test script for new GUI components."""

import tkinter as tk
from tkinter import ttk
import sys
sys.path.insert(0, '/Users/spiedy/Documents/Code/PktGen')

from src.gui.widgets.protocol_selector import ProtocolSelector
from src.gui.field_generator import FieldGenerator
from src.core.packet import PacketBuilder


class TestApp:
    def __init__(self, root):
        self.root = root
        self.root.title("新组件测试")
        self.root.geometry("800x600")
        
        # Protocol data
        self.protocols_by_layer = {
            "链路层": {"Ethernet": "以太网协议"},
            "网络层": {"IP": "IP协议", "VXLAN": "VXLAN协议"},
            "传输层": {"TCP": "TCP协议", "UDP": "UDP协议"},
            "隧道层": {"VXLAN": "VXLAN隧道"},
        }
        
        self.builder = PacketBuilder()
        self.current_protocol = None
        
        self._create_ui()
    
    def _create_ui(self):
        # Main frame
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill='both', expand=True)
        
        # Left side: Protocol Selector
        left = ttk.LabelFrame(main, text="协议选择", padding=10)
        left.pack(side='left', fill='y', padx=(0, 10))
        
        self.protocol_selector = ProtocolSelector(
            left,
            self.protocols_by_layer,
            on_select_callback=self._on_protocol_selected,
            config_dir='src/config'
        )
        self.protocol_selector.pack(fill='x')
        
        # Recent protocols label
        ttk.Label(left, text="最近使用将显示在搜索框下方").pack(pady=10)
        
        # Right side: Field Configuration
        right = ttk.LabelFrame(main, text="字段配置", padding=10)
        right.pack(side='left', fill='both', expand=True)
        
        # Field frame
        self.field_frame = ttk.Frame(right)
        self.field_frame.pack(fill='both', expand=True)
        
        # Message label (initial state)
        self.msg_label = ttk.Label(
            self.field_frame,
            text="请从左侧选择协议",
            font=('Microsoft YaHei', 12)
        )
        self.msg_label.pack(pady=50)
        
        # Field generator
        self.field_generator = FieldGenerator(config_dir='src/config')
        
        # Buttons
        btn_frame = ttk.Frame(right)
        btn_frame.pack(fill='x', pady=(10, 0))
        
        self.add_btn = ttk.Button(
            btn_frame,
            text="➕ 添加协议",
            command=self._on_add_protocol,
            state='disabled'
        )
        self.add_btn.pack(side='left', padx=(0, 10))
        
        self.reset_btn = ttk.Button(
            btn_frame,
            text="🔄 重置字段",
            command=self._on_reset_fields,
            state='disabled'
        )
        self.reset_btn.pack(side='left')
        
        # Bottom: Protocol Stack Preview
        bottom = ttk.LabelFrame(main, text="协议栈预览", padding=10)
        bottom.pack(side='bottom', fill='x', pady=(10, 0))
        
        self.stack_label = ttk.Label(bottom, text="暂无协议")
        self.stack_label.pack()
    
    def _on_protocol_selected(self, protocol_name):
        """Handle protocol selection."""
        self.current_protocol = protocol_name
        
        # Hide message
        self.msg_label.pack_forget()
        
        # Generate fields
        self.field_generator.generate_fields(protocol_name, self.field_frame)
        
        # Enable buttons
        self.add_btn.configure(state='normal')
        self.reset_btn.configure(state='normal')
        
        print(f"Selected: {protocol_name}")
    
    def _on_add_protocol(self):
        """Add protocol to stack."""
        if not self.current_protocol:
            return
        
        # Collect field values
        values = self.field_generator.collect_values()
        print(f"Adding {self.current_protocol} with values: {values}")
        
        # Create protocol (simplified - just print for now)
        from src.core.protocol.ethernet import EthernetProtocol, IPProtocol, TCPProtocol, UDPProtocol
        from src.core.protocol.vxlan import VXLANProtocol
        
        protocol = None
        try:
            if self.current_protocol == "Ethernet":
                protocol = EthernetProtocol(**values)
            elif self.current_protocol == "IP":
                protocol = IPProtocol(**values)
            elif self.current_protocol == "TCP":
                protocol = TCPProtocol(**values)
            elif self.current_protocol == "UDP":
                protocol = UDPProtocol(**values)
            elif self.current_protocol == "VXLAN":
                protocol = VXLANProtocol(**values)
        except Exception as e:
            print(f"Error creating protocol: {e}")
            return
        
        if protocol:
            self.builder.add_protocol(protocol)
            self._update_stack_preview()
            
            # Clear and reset
            self.current_protocol = None
            self.field_generator.generate_fields('', self.field_frame)
            self.msg_label.pack(pady=50)
            self.add_btn.configure(state='disabled')
            self.reset_btn.configure(state='disabled')
            self.protocol_selector.search_var.set('🔍 搜索协议...')
    
    def _on_reset_fields(self):
        """Reset fields to defaults."""
        if self.current_protocol:
            self.field_generator.reset_to_defaults(self.current_protocol)
    
    def _update_stack_preview(self):
        """Update stack preview label."""
        names = self.builder.get_protocol_names()
        if names:
            self.stack_label.configure(text=" → ".join(names))
        else:
            self.stack_label.configure(text="暂无协议")


if __name__ == "__main__":
    root = tk.Tk()
    app = TestApp(root)
    root.mainloop()
