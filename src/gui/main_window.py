"""Main window implementation for PktGen."""

import tkinter as tk
from tkinter import messagebox, ttk

from src.core.packet import PacketBuilder
from src.core.protocol.base_protocol import BaseProtocol
from src.core.protocol.ethernet import EthernetProtocol, IPProtocol, TCPProtocol, UDPProtocol
from src.core.protocol.vxlan import VXLANProtocol


class MainWindow:
    """Main application window with layout from detailed design plan."""

    def __init__(self, root: tk.Tk) -> None:
        """Initialize main window.

        Args:
            root: Tkinter root window.
        """
        self.root = root
        self.builder = PacketBuilder()
        self.current_protocol: BaseProtocol | None = None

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

        # 工具菜单
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="工具", menu=tools_menu)
        tools_menu.add_command(label="选项", command=self._on_options)

        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self._on_about)

    def _create_main_layout(self) -> None:
        """Create main window layout with three sections."""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="5")
        main_frame.pack(fill="both", expand=True)

        # 配置行列权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        # ========== 上方区域：协议选择 + 字段配置 + 操作控制 ==========
        top_frame = ttk.Frame(main_frame)
        top_frame.grid(row=0, column=0, columnspan=2, sticky="nsew", pady=(0, 5))
        top_frame.columnconfigure(0, weight=1)
        top_frame.columnconfigure(1, weight=2)
        top_frame.columnconfigure(2, weight=1)

        # 左侧：协议选择区（按网络分层）
        self._create_protocol_selection_panel(top_frame)

        # 中间：字段配置区
        self._create_field_config_panel(top_frame)

        # 右侧：操作控制区
        self._create_operation_panel(top_frame)

        # ========== 中间区域：报文预览区 ==========
        self._create_preview_panel(main_frame)

        # ========== 下方区域：Scapy命令区（标签页）+ 按钮 ==========
        self._create_bottom_panel(main_frame)

        # 初始化默认协议的字段配置
        self._on_protocol_selected()

    def _create_protocol_selection_panel(self, parent: ttk.Frame) -> None:
        """Create protocol selection panel with combobox dropdown."""
        panel = ttk.LabelFrame(parent, text="协议选择区", padding="5")
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        # 创建协议列表（按网络分层组织）
        self.protocols_by_layer = {
            "链路层": {
                "Ethernet": "Ethernet",
            },
            "网络层": {
                "IP": "IP",
                "VXLAN": "VXLAN",
            },
            "传输层": {
                "TCP": "TCP",
                "UDP": "UDP",
            },
            "隧道层": {
                "VXLAN": "VXLAN",
            },
        }

        # 网络分层选择
        ttk.Label(panel, text="网络分层:").pack(anchor="w", pady=(0, 2))
        self.layer_var = tk.StringVar(value="链路层")
        self.layer_combobox = ttk.Combobox(
            panel,
            textvariable=self.layer_var,
            values=list(self.protocols_by_layer.keys()),
            state="readonly",
            width=25,
        )
        self.layer_combobox.pack(fill="x", pady=(0, 10))
        self.layer_combobox.bind("<<ComboboxSelected>>", self._on_layer_changed)

        # 协议选择
        ttk.Label(panel, text="选择协议:").pack(anchor="w", pady=(0, 2))
        self.protocol_var = tk.StringVar()
        self.protocol_combobox = ttk.Combobox(
            panel,
            textvariable=self.protocol_var,
            state="readonly",
            width=25,
        )
        self.protocol_combobox.pack(fill="x", pady=(0, 10))
        self.protocol_combobox.bind("<<ComboboxSelected>>", self._on_protocol_selected)

        # 初始化协议列表（但不触发字段更新，因为field_frame还未创建）
        layer = self.layer_var.get()
        protocols = list(self.protocols_by_layer.get(layer, {}).keys())
        self.protocol_combobox["values"] = protocols
        if protocols:
            self.protocol_combobox.set(protocols[0])

        # 分隔线
        ttk.Separator(panel, orient="horizontal").pack(fill="x", pady=10)

        # 协议说明
        self.protocol_info_label = ttk.Label(
            panel,
            text="请从上方选择协议",
            wraplength=180,
            justify="left",
        )
        self.protocol_info_label.pack(fill="x", pady=5)

    def _on_layer_changed(self, event: tk.Event | None = None) -> None:
        """Handle layer selection change."""
        self._update_protocol_list()
        # 清除字段配置
        for widget in self.field_frame.winfo_children():
            widget.destroy()
        self.field_entries.clear()
        self.protocol_info_label.config(text="请选择具体协议")

    def _update_protocol_list(self) -> None:
        """Update protocol list based on selected layer."""
        layer = self.layer_var.get()
        protocols = list(self.protocols_by_layer.get(layer, {}).keys())
        self.protocol_combobox["values"] = protocols
        if protocols:
            self.protocol_combobox.set(protocols[0])
            self._on_protocol_selected()
        else:
            self.protocol_combobox.set("")

    def _create_field_config_panel(self, parent: ttk.Frame) -> None:
        """Create field configuration panel."""
        panel = ttk.LabelFrame(parent, text="字段配置区", padding="5")
        panel.grid(row=0, column=1, sticky="nsew", padx=5)

        # 字段配置框架（动态内容）
        self.field_frame = ttk.Frame(panel)
        self.field_frame.pack(fill="both", expand=True)

        # 默认提示
        self.field_label = ttk.Label(
            self.field_frame,
            text="请从左侧选择一个协议",
            font=("Helvetica", 10),
        )
        self.field_label.pack(pady=20)

        # 存储字段输入框的字典
        self.field_entries: dict[str, tk.Entry] = {}

    def _create_operation_panel(self, parent: ttk.Frame) -> None:
        """Create operation control panel."""
        panel = ttk.LabelFrame(parent, text="操作控制区", padding="5")
        panel.grid(row=0, column=2, sticky="nsew", padx=(5, 0))

        # 操作按钮
        ttk.Button(
            panel,
            text="+ 添加协议",
            command=self._on_add_protocol,
        ).pack(fill="x", pady=2)

        ttk.Button(
            panel,
            text="- 删除协议",
            command=self._on_remove_protocol,
        ).pack(fill="x", pady=2)

        ttk.Button(
            panel,
            text="↑ 上移协议",
            command=self._on_move_up,
        ).pack(fill="x", pady=2)

        ttk.Button(
            panel,
            text="↓ 下移协议",
            command=self._on_move_down,
        ).pack(fill="x", pady=2)

        ttk.Separator(panel, orient="horizontal").pack(fill="x", pady=10)

        # 已选协议列表
        ttk.Label(panel, text="已选协议:").pack(anchor="w")
        self.selected_listbox = tk.Listbox(panel, height=8, width=20)
        self.selected_listbox.pack(fill="x", pady=5)

    def _create_preview_panel(self, parent: ttk.Frame) -> None:
        """Create packet preview panel."""
        panel = ttk.LabelFrame(parent, text="报文预览区", padding="5")
        panel.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=5)

        # 协议结构预览
        ttk.Label(panel, text="报文结构预览:").pack(anchor="w")
        self.structure_text = tk.Text(panel, height=6, width=100, font=("Consolas", 9))
        self.structure_text.pack(fill="x", pady=2)

        # 十六进制预览
        ttk.Label(panel, text="报文十六进制预览:").pack(anchor="w")
        self.hex_text = tk.Text(panel, height=8, width=100, font=("Consolas", 9))
        self.hex_text.pack(fill="both", expand=True, pady=2)

    def _create_bottom_panel(self, parent: ttk.Frame) -> None:
        """Create bottom panel with tabs and buttons."""
        panel = ttk.Frame(parent)
        panel.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=5)

        # 创建标签页控件
        self.tab_control = ttk.Notebook(panel)
        self.tab_control.pack(fill="both", expand=True)

        # Scapy命令标签页
        self.scapy_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.scapy_tab, text="Scapy命令")

        self.scapy_text = tk.Text(
            self.scapy_tab,
            height=4,
            width=100,
            font=("Consolas", 10),
        )
        self.scapy_text.pack(fill="both", expand=True, padx=5, pady=5)

        # 状态信息标签页
        self.status_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.status_tab, text="状态信息")

        self.status_info_text = tk.Text(
            self.status_tab,
            height=4,
            width=100,
            font=("Consolas", 10),
        )
        self.status_info_text.pack(fill="both", expand=True, padx=5, pady=5)
        self.status_info_text.insert("1.0", "就绪\n报文长度: 0字节\n协议数量: 0")
        self.status_info_text.config(state="disabled")

        # 按钮区域（水平排列）
        button_frame = ttk.Frame(panel)
        button_frame.pack(fill="x", pady=5)

        ttk.Button(
            button_frame,
            text="生成报文",
            command=self._on_build_packet,
        ).pack(side="left", padx=2)

        ttk.Button(
            button_frame,
            text="复制报文",
            command=self._on_copy_packet,
        ).pack(side="left", padx=2)

        ttk.Button(
            button_frame,
            text="导出报文",
            command=self._on_export_packet,
        ).pack(side="left", padx=2)

        ttk.Button(
            button_frame,
            text="清空报文",
            command=self._on_clear,
        ).pack(side="left", padx=2)

        ttk.Button(
            button_frame,
            text="保存配置",
            command=self._on_save_config,
        ).pack(side="left", padx=2)

        ttk.Button(
            button_frame,
            text="加载配置",
            command=self._on_load_config,
        ).pack(side="left", padx=2)

    def _create_status_bar(self) -> None:
        """Create status bar."""
        self.status_bar = ttk.Label(
            self.root,
            text="就绪",
            relief=tk.SUNKEN,
            anchor="w",
        )
        self.status_bar.pack(side="bottom", fill="x")

    def _on_protocol_selected(self, event: tk.Event | None = None) -> None:
        """Handle protocol selection from combobox."""
        protocol_name = self.protocol_var.get()
        if not protocol_name:
            return

        # 清除之前的字段配置
        for widget in self.field_frame.winfo_children():
            widget.destroy()

        self.field_entries.clear()

        # 根据协议类型创建字段配置界面
        protocol_info = {
            "Ethernet": "以太网协议 - 数据链路层",
            "IP": "IPv4协议 - 网络层",
            "TCP": "TCP协议 - 传输层（可靠传输）",
            "UDP": "UDP协议 - 传输层（无连接）",
            "VXLAN": "VXLAN隧道协议 - 虚拟可扩展局域网",
        }

        if protocol_name == "Ethernet":
            self._create_ethernet_fields()
        elif protocol_name == "IP":
            self._create_ip_fields()
        elif protocol_name == "TCP":
            self._create_tcp_fields()
        elif protocol_name == "UDP":
            self._create_udp_fields()
        elif protocol_name == "VXLAN":
            self._create_vxlan_fields()
        else:
            # 显示提示
            ttk.Label(
                self.field_frame,
                text=f"协议 {protocol_name} 配置",
            ).pack(pady=20)

        # 更新协议说明
        info = protocol_info.get(protocol_name, "请配置协议参数")
        self.protocol_info_label.config(text=info)

        self.current_protocol_name = protocol_name

    def _create_ethernet_fields(self) -> None:
        """Create Ethernet protocol fields."""
        ttk.Label(self.field_frame, text="源MAC:").grid(row=0, column=0, sticky="w", pady=2)
        src_mac = ttk.Entry(self.field_frame, width=30)
        src_mac.insert(0, "00:00:00:00:00:01")
        src_mac.grid(row=0, column=1, sticky="w", pady=2)
        self.field_entries["src_mac"] = src_mac

        ttk.Label(self.field_frame, text="目的MAC:").grid(row=1, column=0, sticky="w", pady=2)
        dst_mac = ttk.Entry(self.field_frame, width=30)
        dst_mac.insert(0, "00:00:00:00:00:02")
        dst_mac.grid(row=1, column=1, sticky="w", pady=2)
        self.field_entries["dst_mac"] = dst_mac

    def _create_ip_fields(self) -> None:
        """Create IP protocol fields."""
        ttk.Label(self.field_frame, text="源IP:").grid(row=0, column=0, sticky="w", pady=2)
        src_ip = ttk.Entry(self.field_frame, width=30)
        src_ip.insert(0, "192.168.1.1")
        src_ip.grid(row=0, column=1, sticky="w", pady=2)
        self.field_entries["src"] = src_ip

        ttk.Label(self.field_frame, text="目的IP:").grid(row=1, column=0, sticky="w", pady=2)
        dst_ip = ttk.Entry(self.field_frame, width=30)
        dst_ip.insert(0, "192.168.1.2")
        dst_ip.grid(row=1, column=1, sticky="w", pady=2)
        self.field_entries["dst"] = dst_ip

    def _create_tcp_fields(self) -> None:
        """Create TCP protocol fields."""
        ttk.Label(self.field_frame, text="源端口:").grid(row=0, column=0, sticky="w", pady=2)
        sport = ttk.Entry(self.field_frame, width=30)
        sport.insert(0, "1234")
        sport.grid(row=0, column=1, sticky="w", pady=2)
        self.field_entries["sport"] = sport

        ttk.Label(self.field_frame, text="目的端口:").grid(row=1, column=0, sticky="w", pady=2)
        dport = ttk.Entry(self.field_frame, width=30)
        dport.insert(0, "80")
        dport.grid(row=1, column=1, sticky="w", pady=2)
        self.field_entries["dport"] = dport

    def _create_udp_fields(self) -> None:
        """Create UDP protocol fields."""
        ttk.Label(self.field_frame, text="源端口:").grid(row=0, column=0, sticky="w", pady=2)
        sport = ttk.Entry(self.field_frame, width=30)
        sport.insert(0, "53")
        sport.grid(row=0, column=1, sticky="w", pady=2)
        self.field_entries["sport"] = sport

        ttk.Label(self.field_frame, text="目的端口:").grid(row=1, column=0, sticky="w", pady=2)
        dport = ttk.Entry(self.field_frame, width=30)
        dport.insert(0, "53")
        dport.grid(row=1, column=1, sticky="w", pady=2)
        self.field_entries["dport"] = dport

    def _create_vxlan_fields(self) -> None:
        """Create VXLAN protocol fields."""
        ttk.Label(self.field_frame, text="VNI:").grid(row=0, column=0, sticky="w", pady=2)
        vni = ttk.Entry(self.field_frame, width=30)
        vni.insert(0, "12345")
        vni.grid(row=0, column=1, sticky="w", pady=2)
        self.field_entries["vni"] = vni

        ttk.Label(self.field_frame, text="源UDP端口:").grid(row=1, column=0, sticky="w", pady=2)
        src_port = ttk.Entry(self.field_frame, width=30)
        src_port.insert(0, "4789")
        src_port.grid(row=1, column=1, sticky="w", pady=2)
        self.field_entries["src_port"] = src_port

        ttk.Label(self.field_frame, text="目的UDP端口:").grid(row=2, column=0, sticky="w", pady=2)
        dst_port = ttk.Entry(self.field_frame, width=30)
        dst_port.insert(0, "4789")
        dst_port.grid(row=2, column=1, sticky="w", pady=2)
        self.field_entries["dst_port"] = dst_port

    def _on_add_protocol(self) -> None:
        """Handle add protocol action."""
        if not hasattr(self, "current_protocol_name"):
            self.status_bar.config(text="请先选择一个协议")
            return

        protocol_name = self.current_protocol_name

        # 创建协议实例
        protocol: BaseProtocol | None = None
        try:
            if protocol_name == "Ethernet":
                protocol = EthernetProtocol(
                    src_mac=self.field_entries["src_mac"].get(),
                    dst_mac=self.field_entries["dst_mac"].get(),
                )
            elif protocol_name == "IP":
                protocol = IPProtocol(
                    src=self.field_entries["src"].get(),
                    dst=self.field_entries["dst"].get(),
                )
            elif protocol_name == "TCP":
                protocol = TCPProtocol(
                    sport=int(self.field_entries["sport"].get()),
                    dport=int(self.field_entries["dport"].get()),
                )
            elif protocol_name == "UDP":
                protocol = UDPProtocol(
                    sport=int(self.field_entries["sport"].get()),
                    dport=int(self.field_entries["dport"].get()),
                )
            elif protocol_name == "VXLAN":
                protocol = VXLANProtocol(
                    vni=int(self.field_entries["vni"].get()),
                    src_port=int(self.field_entries["src_port"].get()),
                    dst_port=int(self.field_entries["dst_port"].get()),
                )

            if protocol:
                self.builder.add_protocol(protocol)
                self.selected_listbox.insert(tk.END, protocol_name)
                self._update_preview()
                self._update_status_info()
                self.status_bar.config(text=f"已添加 {protocol_name}")

        except (ValueError, KeyError) as e:
            self.status_bar.config(text=f"添加失败: {e}")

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
            self._update_status_info()
            self.status_bar.config(text=f"已删除 {protocol_name}")
        except ValueError:
            self.status_bar.config(text=f"删除失败: {protocol_name}")

    def _on_move_up(self) -> None:
        """Handle move up action."""
        # TODO: 实现协议上移功能
        self.status_bar.config(text="上移功能待实现")

    def _on_move_down(self) -> None:
        """Handle move down action."""
        # TODO: 实现协议下移功能
        self.status_bar.config(text="下移功能待实现")

    def _on_build_packet(self) -> None:
        """Handle build packet action."""
        if self.builder.get_protocol_count() == 0:
            self.status_bar.config(text="请先添加协议")
            return

        packet = self.builder.build_packet()
        self._update_hex_preview(packet)
        self._update_status_info()
        self.status_bar.config(text=f"报文已生成，长度: {len(packet)} 字节")

    def _on_copy_packet(self) -> None:
        """Handle copy packet action."""
        if self.builder.get_protocol_count() == 0:
            self.status_bar.config(text="无报文可复制")
            return

        packet = self.builder.build_packet()
        # 复制十六进制字符串到剪贴板
        hex_str = packet.hex()
        self.root.clipboard_clear()
        self.root.clipboard_append(hex_str)
        self.status_bar.config(text="报文已复制到剪贴板")

    def _on_export_packet(self) -> None:
        """Handle export packet action."""
        # TODO: 实现导出功能
        self.status_bar.config(text="导出功能待实现")

    def _on_clear(self) -> None:
        """Handle clear action."""
        self.builder.clear()
        self.selected_listbox.delete(0, tk.END)
        self.structure_text.delete("1.0", tk.END)
        self.hex_text.delete("1.0", tk.END)
        self.scapy_text.delete("1.0", tk.END)
        self._update_status_info()
        self.status_bar.config(text="已清空")

    def _on_save_config(self) -> None:
        """Handle save config action."""
        # TODO: 实现保存配置功能
        self.status_bar.config(text="保存配置功能待实现")

    def _on_load_config(self) -> None:
        """Handle load config action."""
        # TODO: 实现加载配置功能
        self.status_bar.config(text="加载配置功能待实现")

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

    def _on_options(self) -> None:
        """Handle options action."""
        self.status_bar.config(text="选项功能待实现")

    def _on_about(self) -> None:
        """Handle about action."""
        messagebox.showinfo(
            "关于",
            "PktGen - 报文构造工具\n\n"
            "版本: 0.1.0\n"
            "使用 Python + Tkinter 开发\n"
            "支持 VXLAN、GRE、IP-in-IP 隧道协议",
        )

    def _update_preview(self) -> None:
        """Update preview panels."""
        # 更新结构预览
        names = self.builder.get_protocol_names()
        self.structure_text.delete("1.0", tk.END)

        if names:
            # 显示树状结构
            indent = "  "
            lines = []
            for i, name in enumerate(names):
                prefix = indent * i + ("└─ " if i > 0 else "")
                lines.append(f"{prefix}{name}")
            self.structure_text.insert("1.0", "\n".join(lines))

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

    def _update_status_info(self) -> None:
        """Update status information tab."""
        self.status_info_text.config(state="normal")
        self.status_info_text.delete("1.0", tk.END)

        packet_len = self.builder.get_packet_length()
        protocol_count = self.builder.get_protocol_count()

        info = f"就绪\n报文长度: {packet_len}字节\n协议数量: {protocol_count}"
        self.status_info_text.insert("1.0", info)
        self.status_info_text.config(state="disabled")
