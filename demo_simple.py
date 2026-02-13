"""Simple demo of new protocol selector and field generator."""

import tkinter as tk
from tkinter import ttk
import sys
sys.path.insert(0, '/Users/spiedy/Documents/Code/PktGen')

from src.gui.widgets.protocol_selector import ProtocolSelector
from src.gui.field_generator import FieldGenerator


class SimpleDemo:
    def __init__(self, root):
        self.root = root
        self.root.title("新功能演示 - 协议选择与字段配置")
        self.root.geometry("900x700")
        
        self.protocols_by_layer = {
            "链路层": {"Ethernet": "以太网协议 - 数据链路层"},
            "网络层": {"IP": "IPv4协议 - 网络层", "VXLAN": "VXLAN隧道协议"},
            "传输层": {"TCP": "TCP协议 - 传输层", "UDP": "UDP协议 - 传输层"},
            "隧道层": {"VXLAN": "VXLAN隧道协议"},
        }
        
        self._create_ui()
    
    def _create_ui(self):
        # Title
        title = ttk.Label(
            self.root, 
            text="协议构造工具 - 新界面演示", 
            font=('Microsoft YaHei', 16, 'bold')
        )
        title.pack(pady=10)
        
        # Main container
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill='both', expand=True)
        
        # Left: Protocol Selector
        left_frame = ttk.LabelFrame(main, text="步骤1: 选择协议", padding=10)
        left_frame.pack(side='left', fill='y', padx=(0, 10))
        
        # Protocol selector component
        self.selector = ProtocolSelector(
            left_frame,
            self.protocols_by_layer,
            on_select_callback=self._on_protocol_selected,
            config_dir='src/config'
        )
        self.selector.pack(fill='x')
        
        # Instructions
        instructions = ttk.Label(
            left_frame,
            text="\n使用说明：\n"
                 "1. 点击搜索框展开协议列表\n"
                 "2. 输入关键字过滤协议\n"
                 "3. 选择协议后自动加载字段\n"
                 "4. 可切换📋分层/📄平铺视图\n"
                 "5. 最近使用显示在顶部快捷栏",
            font=('Microsoft YaHei', 9),
            justify='left'
        )
        instructions.pack(pady=20, anchor='w')
        
        # Right: Field Configuration
        right_frame = ttk.LabelFrame(main, text="步骤2: 配置字段", padding=10)
        right_frame.pack(side='left', fill='both', expand=True)
        
        # Status label
        self.status_label = ttk.Label(
            right_frame,
            text="请从左侧选择协议",
            font=('Microsoft YaHei', 12),
            foreground='gray'
        )
        self.status_label.pack(pady=100)
        
        # Field frame (hidden initially)
        self.field_frame = ttk.Frame(right_frame)
        
        # Buttons frame
        self.btn_frame = ttk.Frame(right_frame)
        
        self.add_btn = ttk.Button(
            self.btn_frame,
            text="➕ 添加协议",
            command=self._on_add
        )
        self.add_btn.pack(side='left', padx=(0, 10))
        
        self.reset_btn = ttk.Button(
            self.btn_frame,
            text="🔄 重置字段",
            command=self._on_reset
        )
        self.reset_btn.pack(side='left')
        
        # Field generator
        self.generator = FieldGenerator(config_dir='src/config')
        self.current_protocol = None
        
        # Bottom: Log
        bottom = ttk.LabelFrame(self.root, text="操作日志", padding=5)
        bottom.pack(side='bottom', fill='x', padx=10, pady=10)
        
        self.log_text = tk.Text(bottom, height=6, font=('Consolas', 9))
        self.log_text.pack(fill='both', expand=True)
        self.log("系统就绪。请点击搜索框选择协议。\n")
    
    def _on_protocol_selected(self, protocol_name):
        """Handle protocol selection."""
        self.current_protocol = protocol_name
        self.log(f"✓ 已选择协议: {protocol_name}")
        
        # Hide status, show field frame
        self.status_label.pack_forget()
        self.field_frame.pack(fill='both', expand=True)
        
        # Generate fields
        self.generator.generate_fields(protocol_name, self.field_frame)
        
        # Show buttons
        self.btn_frame.pack(fill='x', pady=(10, 0))
        
        self.log(f"  已加载 {protocol_name} 的所有字段")
    
    def _on_add(self):
        """Simulate add protocol."""
        if not self.current_protocol:
            return
        
        values = self.generator.collect_values()
        self.log(f"\n➕ 添加协议: {self.current_protocol}")
        self.log(f"   字段值: {values}")
        
        # Reset
        self.current_protocol = None
        for widget in self.field_frame.winfo_children():
            widget.destroy()
        self.field_frame.pack_forget()
        self.btn_frame.pack_forget()
        self.status_label.pack(pady=100)
        
        self.log("   ✓ 协议已添加到栈")
        self.log("   请继续选择下一个协议\n")
    
    def _on_reset(self):
        """Reset fields."""
        if self.current_protocol:
            self.generator.reset_to_defaults(self.current_protocol)
            self.log(f"🔄 已重置 {self.current_protocol} 字段为默认值")
    
    def log(self, message):
        """Add log message."""
        self.log_text.insert('end', message + '\n')
        self.log_text.see('end')


if __name__ == "__main__":
    root = tk.Tk()
    app = SimpleDemo(root)
    root.mainloop()
