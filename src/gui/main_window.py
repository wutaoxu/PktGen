"""Main window implementation for PktGen."""

import tkinter as tk
from tkinter import messagebox, ttk

from src.core.packet import PacketBuilder
from src.core.protocol.base_protocol import BaseProtocol
from src.core.protocol.ethernet import EthernetProtocol, IPProtocol, TCPProtocol
from src.core.protocol.vxlan import VXLANProtocol


class MainWindow:
    """Main application window."""

    def __init__(self, root: tk.Tk) -> None:
        """Initialize main window.

        Args:
            root: Tkinter root window.
        """
        self.root = root
        self.builder = PacketBuilder()

        self._create_menu()
        self._create_main_layout()
        self._create_status_bar()

    def _create_menu(self) -> None:
        """Create application menu."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="新建", command=self._on_new)
        file_menu.add_command(label="打开", command=self._on_open)
        file_menu.add_command(label="保存", command=self._on_save)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)

        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self._on_about)

    def _create_main_layout(self) -> None:
        """Create main window layout."""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky="nsew")

        # 配置行列权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)

        # 标题
        title_label = ttk.Label(
            main_frame,
            text="PktGen - 报文构造工具",
            font=("Helvetica", 16, "bold"),
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))

        # 协议选择区
        self._create_protocol_panel(main_frame)

        # 报文预览区
        self._create_preview_panel(main_frame)

        # 操作区
        self._create_action_panel(main_frame)

    def _create_protocol_panel(self, parent: ttk.Frame) -> None:
        """Create protocol selection panel."""
        # 左侧协议选择框架
        protocol_frame = ttk.LabelFrame(parent, text="协议选择", padding="10")
        protocol_frame.grid(row=1, column=0, sticky="nsw", padx=(0, 10))

        # 协议列表
        ttk.Label(protocol_frame, text="可用协议:").pack(anchor="w")

        self.protocol_listbox = tk.Listbox(protocol_frame, height=15, width=20)
        self.protocol_listbox.pack(fill="both", expand=True, pady=5)

        # 添加协议到列表
        protocols = [
            "Ethernet",
            "IP",
            "TCP",
            "UDP",
            "VXLAN",
        ]
        for protocol in protocols:
            self.protocol_listbox.insert(tk.END, protocol)

        # 添加按钮
        ttk.Button(
            protocol_frame,
            text="+ 添加协议",
            command=self._on_add_protocol,
        ).pack(fill="x", pady=2)

        ttk.Button(
            protocol_frame,
            text="- 删除协议",
            command=self._on_remove_protocol,
        ).pack(fill="x", pady=2)

    def _create_preview_panel(self, parent: ttk.Frame) -> None:
        """Create packet preview panel."""
        # 中间预览框架
        preview_frame = ttk.LabelFrame(parent, text="报文预览", padding="10")
        preview_frame.grid(row=1, column=1, sticky="nsew", padx=5)

        # 协议结构预览
        ttk.Label(preview_frame, text="协议结构:").pack(anchor="w")
        self.structure_text = tk.Text(preview_frame, height=10, width=60)
        self.structure_text.pack(fill="both", expand=True, pady=5)

        # 十六进制预览
        ttk.Label(preview_frame, text="十六进制预览:").pack(anchor="w")
        self.hex_text = tk.Text(preview_frame, height=10, width=60)
        self.hex_text.pack(fill="both", expand=True, pady=5)

    def _create_action_panel(self, parent: ttk.Frame) -> None:
        """Create action panel."""
        # 右侧操作框架
        action_frame = ttk.LabelFrame(parent, text="操作", padding="10")
        action_frame.grid(row=1, column=2, sticky="nsw", padx=(10, 0))

        # 已选协议列表
        ttk.Label(action_frame, text="已选协议:").pack(anchor="w")
        self.selected_listbox = tk.Listbox(action_frame, height=10, width=20)
        self.selected_listbox.pack(fill="x", pady=5)

        # Scapy命令
        ttk.Label(action_frame, text="Scapy命令:").pack(anchor="w", pady=(10, 0))
        self.scapy_text = tk.Text(action_frame, height=5, width=25)
        self.scapy_text.pack(fill="x", pady=5)

        # 操作按钮
        ttk.Button(
            action_frame,
            text="生成报文",
            command=self._on_build_packet,
        ).pack(fill="x", pady=2)

        ttk.Button(
            action_frame,
            text="复制命令",
            command=self._on_copy_command,
        ).pack(fill="x", pady=2)

        ttk.Button(
            action_frame,
            text="清空报文",
            command=self._on_clear,
        ).pack(fill="x", pady=2)

    def _create_status_bar(self) -> None:
        """Create status bar."""
        self.status_bar = ttk.Label(
            self.root,
            text="就绪",
            relief=tk.SUNKEN,
            anchor="w",
        )
        self.status_bar.grid(row=1, column=0, sticky="ew")

    def _on_new(self) -> None:
        """Handle new action."""
        self._on_clear()
        self.status_bar.config(text="新建报文")

    def _on_open(self) -> None:
        """Handle open action."""
        self.status_bar.config(text="打开文件功能待实现")

    def _on_save(self) -> None:
        """Handle save action."""
        self.status_bar.config(text="保存文件功能待实现")

    def _on_about(self) -> None:
        """Handle about action."""
        messagebox.showinfo(
            "关于",
            "PktGen - 报文构造工具\n\n"
            "版本: 0.1.0\n"
            "使用 Python + Tkinter 开发\n"
            "支持 VXLAN、GRE、IP-in-IP 隧道协议",
        )

    def _on_add_protocol(self) -> None:
        """Handle add protocol action."""
        selection = self.protocol_listbox.curselection()
        if not selection:
            return

        protocol_name = self.protocol_listbox.get(selection[0])

        # 根据协议名创建协议实例
        protocol: BaseProtocol
        if protocol_name == "Ethernet":
            protocol = EthernetProtocol()
        elif protocol_name == "IP":
            protocol = IPProtocol()
        elif protocol_name == "TCP":
            protocol = TCPProtocol()
        elif protocol_name == "VXLAN":
            protocol = VXLANProtocol(vni=12345)
        else:
            return

        self.builder.add_protocol(protocol)
        self.selected_listbox.insert(tk.END, protocol_name)
        self._update_preview()
        self.status_bar.config(text=f"已添加 {protocol_name}")

    def _on_remove_protocol(self) -> None:
        """Handle remove protocol action."""
        selection = self.selected_listbox.curselection()
        if not selection:
            return

        protocol_name = self.selected_listbox.get(selection[0])
        try:
            self.builder.remove_protocol(protocol_name)
            self.selected_listbox.delete(selection[0])
            self._update_preview()
            self.status_bar.config(text=f"已删除 {protocol_name}")
        except ValueError:
            self.status_bar.config(text=f"删除失败: {protocol_name}")

    def _on_build_packet(self) -> None:
        """Handle build packet action."""
        if self.builder.get_protocol_count() == 0:
            self.status_bar.config(text="请先添加协议")
            return

        packet = self.builder.build_packet()
        self._update_hex_preview(packet)
        self.status_bar.config(text=f"报文已生成，长度: {len(packet)} 字节")

    def _on_copy_command(self) -> None:
        """Handle copy command action."""
        command = self.builder.get_scapy_command()
        if command:
            self.root.clipboard_clear()
            self.root.clipboard_append(command)
            self.status_bar.config(text="Scapy命令已复制到剪贴板")

    def _on_clear(self) -> None:
        """Handle clear action."""
        self.builder.clear()
        self.selected_listbox.delete(0, tk.END)
        self.structure_text.delete("1.0", tk.END)
        self.hex_text.delete("1.0", tk.END)
        self.scapy_text.delete("1.0", tk.END)
        self.status_bar.config(text="已清空")

    def _update_preview(self) -> None:
        """Update preview panels."""
        # 更新结构预览
        names = self.builder.get_protocol_names()
        structure = " -> ".join(names) if names else "无"
        self.structure_text.delete("1.0", tk.END)
        self.structure_text.insert("1.0", structure)

        # 更新Scapy命令
        command = self.builder.get_scapy_command()
        self.scapy_text.delete("1.0", tk.END)
        self.scapy_text.insert("1.0", command)

    def _update_hex_preview(self, packet: bytes) -> None:
        """Update hex preview.

        Args:
            packet: Packet bytes to display.
        """
        self.hex_text.delete("1.0", tk.END)

        # 格式化十六进制显示
        lines = []
        for i in range(0, len(packet), 16):
            chunk = packet[i : i + 16]
            hex_part = " ".join(f"{b:02X}" for b in chunk)
            lines.append(f"{i:04X}: {hex_part}")

        self.hex_text.insert("1.0", "\n".join(lines))
