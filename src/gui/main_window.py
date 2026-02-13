"""Main window implementation for PktGen - v2.0 Layout (Fixed)."""

import tkinter as tk
from tkinter import messagebox, ttk

from src.core.packet import PacketBuilder
from src.core.protocol.base_protocol import BaseProtocol
from src.core.protocol.ethernet import (
    EthernetProtocol,
    IPProtocol,
    TCPProtocol,
    UDPProtocol,
)
from src.core.protocol.vxlan import VXLANProtocol


class MainWindow:
    """Main application window with v2.0 layout."""

    def __init__(self, root: tk.Tk) -> None:
        """Initialize main window.

        Args:
            root: Tkinter root window.
        """
        self.root = root
        self.builder = PacketBuilder()
        self.current_protocol_name: str = ""

        # 协议分层数据结构
        self.protocols_by_layer = {
            "链路层": {
                "Ethernet": "以太网协议 - 数据链路层",
            },
            "网络层": {
                "IP": "IPv4协议 - 网络层",
                "VXLAN": "VXLAN隧道协议 - 虚拟可扩展局域网 ⭐",
            },
            "传输层": {
                "TCP": "TCP协议 - 传输层（可靠传输）",
                "UDP": "UDP协议 - 传输层（无连接）",
            },
            "隧道层": {
                "VXLAN": "VXLAN隧道协议 - 虚拟可扩展局域网 ⭐",
            },
        }

        # 配置ttk样式 - 增大字体
        self._configure_styles()

        self._create_menu()
        self._create_main_layout()
        self._create_status_bar()

    def _configure_styles(self) -> None:
        """Configure ttk styles with larger fonts."""
        style = ttk.Style()

        # 移除Notebook默认边距
        style.configure("TNotebook", padding=0)

        # 增大LabelFrame标题字体
        style.configure("TLabelframe.Label", font=("Microsoft YaHei", 11, "bold"))

        # Treeview字体
        style.configure("Treeview", font=("Microsoft YaHei", 10))
        style.configure("Treeview.Heading", font=("Microsoft YaHei", 10, "bold"))

        # 按钮字体
        style.configure("TButton", font=("Microsoft YaHei", 10))

        # 标签字体
        style.configure("TLabel", font=("Microsoft YaHei", 10))

        # Entry字体
        style.configure("TEntry", font=("Microsoft YaHei", 10))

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
        """Create main layout with PanedWindow."""
        # 配置根窗口
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        # 1. 主容器 - 使用Frame而不是直接pack PanedWindow
        main_container = ttk.Frame(self.root)
        main_container.pack(fill="both", expand=True)
        main_container.columnconfigure(0, weight=1)
        main_container.rowconfigure(0, weight=1)

        # 2. 主PanedWindow (垂直)
        self.main_paned = ttk.PanedWindow(main_container, orient="vertical")
        self.main_paned.grid(row=0, column=0, sticky="nsew")

        # 3. 上方区域 - 水平PanedWindow
        self.top_paned = ttk.PanedWindow(self.main_paned, orient="horizontal")
        self.main_paned.add(self.top_paned, weight=3)

        # 4. 中间区域 - 水平PanedWindow
        self.preview_paned = ttk.PanedWindow(self.main_paned, orient="horizontal")
        self.main_paned.add(self.preview_paned, weight=2)

        # 5. 下方区域 - 使用Frame填满宽度
        self.bottom_frame = ttk.Frame(self.main_paned)
        self.main_paned.add(self.bottom_frame, weight=1)

        # 配置bottom_frame填满
        self.bottom_frame.columnconfigure(0, weight=1)
        self.bottom_frame.rowconfigure(0, weight=1)
        self.bottom_frame.rowconfigure(1, weight=0)

        # 6. 创建各面板
        self._create_protocol_selection_panel()
        self._create_field_config_panel()
        self._create_preview_panel()
        self._create_bottom_panel()

        # 7. 设置初始分割位置
        self.root.after(100, self._set_initial_sash_positions)

        # 8. 绑定窗口大小改变事件
        self.root.bind("<Configure>", self._on_window_configure)

        # 9. 初始化默认协议
        self._on_protocol_selected()

    def _on_window_configure(self, event: tk.Event | None = None) -> None:
        """Handle window resize to sync panel widths."""
        if event and event.widget == self.root:
            self._sync_panel_widths()

    def _sync_panel_widths(self) -> None:
        """Sync preview panel width with top panel."""
        try:
            top_width = self.top_paned.winfo_width()
            if top_width > 0:
                # 预览区分割条在中间位置
                self.preview_paned.sashpos(0, top_width // 2)
        except tk.TclError:
            pass

    def _set_initial_sash_positions(self) -> None:
        """Set initial sash positions after window is rendered."""
        try:
            self.top_paned.sashpos(0, 220)
            top_width = self.top_paned.winfo_width()
            if top_width > 0:
                self.preview_paned.sashpos(0, top_width // 2)
        except tk.TclError:
            pass

    def _create_protocol_selection_panel(self) -> None:
        """Create protocol selection panel with tree view."""
        panel = ttk.LabelFrame(self.top_paned, text="协议选择区", padding="0")
        self.top_paned.add(panel, weight=1)

        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(1, weight=1)

        # 搜索框
        self.protocol_search = ttk.Entry(panel, font=("Microsoft YaHei", 10))
        self.protocol_search.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        self.protocol_search.insert(0, "🔍 搜索协议...")
        self.protocol_search.bind("<FocusIn>", self._on_search_focus)
        self.protocol_search.bind("<KeyRelease>", self._filter_protocols)

        # 协议树
        tree_frame = ttk.Frame(panel)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)

        self.protocol_tree = ttk.Treeview(
            tree_frame,
            show="tree",
            selectmode="browse",
            height=10,
        )
        scrollbar = ttk.Scrollbar(
            tree_frame,
            orient="vertical",
            command=self.protocol_tree.yview,
        )
        self.protocol_tree.configure(yscrollcommand=scrollbar.set)

        self.protocol_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.protocol_tree.bind(
            "<MouseWheel>",
            lambda e: self.protocol_tree.yview_scroll(int(-1 * (e.delta / 120)), "units"),
        )

        self._populate_protocol_tree()
        self.protocol_tree.bind("<<TreeviewSelect>>", self._on_protocol_selected)

    def _populate_protocol_tree(self) -> None:
        """Populate protocol tree with all protocols."""
        for item in self.protocol_tree.get_children():
            self.protocol_tree.delete(item)

        for layer_name, protocols in self.protocols_by_layer.items():
            layer_node = self.protocol_tree.insert(
                "",
                "end",
                text=layer_name,
                open=True,
                tags=("layer",),
            )
            for protocol_name in protocols.keys():
                self.protocol_tree.insert(
                    layer_node,
                    "end",
                    text=protocol_name,
                    tags=("protocol",),
                )

        self.protocol_tree.tag_configure("layer", font=("Microsoft YaHei", 10, "bold"))
        self.protocol_tree.tag_configure("protocol", font=("Microsoft YaHei", 10))

    def _create_field_config_panel(self) -> None:
        """Create field configuration panel with scrolling and buttons."""
        panel = ttk.LabelFrame(self.top_paned, text="字段配置区", padding="0")
        self.top_paned.add(panel, weight=3)

        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(0, weight=1)
        panel.rowconfigure(1, weight=0)

        # Canvas区域
        canvas_frame = ttk.Frame(panel)
        canvas_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        canvas_frame.columnconfigure(0, weight=1)
        canvas_frame.rowconfigure(0, weight=1)

        self.field_canvas = tk.Canvas(canvas_frame, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(
            canvas_frame,
            orient="vertical",
            command=self.field_canvas.yview,
        )
        self.field_frame = ttk.Frame(self.field_canvas)

        # 设置滚动区域和智能滚动控制
        self._scroll_enabled = False
        
        def update_scrollregion(event: object = None) -> None:
            """Update scroll region and show/hide scrollbar based on content."""
            self.field_canvas.update_idletasks()
            bbox = self.field_canvas.bbox("all")
            if bbox:
                content_height = bbox[3] - bbox[1]
                canvas_height = self.field_canvas.winfo_height()
                
                if content_height > canvas_height:
                    # 需要滚动
                    self.field_canvas.configure(scrollregion=bbox)
                    self.scrollbar.grid(row=0, column=1, sticky="ns")
                    self._scroll_enabled = True
                else:
                    # 不需要滚动
                    self.field_canvas.configure(scrollregion=(0, 0, 0, 0))
                    self.scrollbar.grid_remove()
                    self._scroll_enabled = False

        self.field_frame.bind("<Configure>", update_scrollregion)

        self.canvas_window = self.field_canvas.create_window(
            (0, 0),
            window=self.field_frame,
            anchor="nw",
        )

        self.field_canvas.bind("<Configure>", self._on_canvas_configure)
        self.field_canvas.bind("<MouseWheel>", self._on_field_mousewheel)

        self.field_canvas.configure(yscrollcommand=self.scrollbar.set)

        self.field_canvas.grid(row=0, column=0, sticky="nsew")
        # 初始隐藏滚动条
        self.scrollbar.grid(row=0, column=1, sticky="ns")
        self.scrollbar.grid_remove()

        self.field_frame.columnconfigure(1, weight=1)
        self.field_frame.columnconfigure(3, weight=1)

        # 按钮区
        button_frame = ttk.Frame(panel)
        button_frame.grid(row=1, column=0, sticky="ew", padx=0, pady=(5, 0))
        button_frame.grid_propagate(False)
        button_frame.configure(height=45)

        ttk.Button(
            button_frame,
            text="➕ 添加此协议",
            command=self._on_add_protocol,
        ).pack(side="left", padx=(0, 5))

        ttk.Button(
            button_frame,
            text="🔄 重置字段",
            command=self._on_reset_fields,
        ).pack(side="left")

        self.field_entries: dict[str, tk.Entry] = {}

    def _on_canvas_configure(self, event: tk.Event | None = None) -> None:
        """Handle canvas resize."""
        width = self.field_canvas.winfo_width()
        self.field_canvas.itemconfig(self.canvas_window, width=width)

    def _create_preview_panel(self) -> None:
        """Create preview panel with left-right split."""
        # 左栏
        left_frame = ttk.LabelFrame(
            self.preview_paned,
            text="协议结构预览",
            padding="0",
        )
        self.preview_paned.add(left_frame, weight=1)

        left_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(0, weight=1)

        tree_frame = ttk.Frame(left_frame)
        tree_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)

        self.structure_tree = ttk.Treeview(
            tree_frame,
            show="tree",
            columns=("actions",),
            height=8,
        )
        self.structure_tree.heading("#0", text="协议层次")

        scrollbar = ttk.Scrollbar(
            tree_frame,
            orient="vertical",
            command=self.structure_tree.yview,
        )
        self.structure_tree.configure(yscrollcommand=scrollbar.set)

        self.structure_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.structure_tree.bind(
            "<MouseWheel>",
            lambda e: self.structure_tree.yview_scroll(int(-1 * (e.delta / 120)), "units"),
        )
        self.structure_tree.bind("<Button-3>", self._show_tree_context_menu)

        # 右栏
        right_frame = ttk.LabelFrame(
            self.preview_paned,
            text="十六进制预览",
            padding="0",
        )
        self.preview_paned.add(right_frame, weight=1)

        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(0, weight=1)

        text_frame = ttk.Frame(right_frame)
        text_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)

        # Use a monospace font available on all platforms
        self.hex_text = tk.Text(
            text_frame,
            font=("Menlo", 10),
            wrap="none",
            height=8,
            tabs="48",  # Set tab stop for alignment
        )
        h_scrollbar = ttk.Scrollbar(
            text_frame,
            orient="horizontal",
            command=self.hex_text.xview,
        )
        v_scrollbar = ttk.Scrollbar(
            text_frame,
            command=self.hex_text.yview,
        )

        self.hex_text.configure(
            xscrollcommand=h_scrollbar.set,
            yscrollcommand=v_scrollbar.set,
        )

        self.hex_text.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")

    def _create_bottom_panel(self) -> None:
        """Create bottom panel with tabs and buttons."""
        # 关键修复：使用grid填满bottom_frame
        self.tab_control = ttk.Notebook(self.bottom_frame)
        self.tab_control.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)

        # Scapy命令标签页
        self.scapy_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.scapy_tab, text="Scapy命令")

        self.scapy_tab.columnconfigure(0, weight=1)
        self.scapy_tab.rowconfigure(0, weight=1)

        self.scapy_text = tk.Text(
            self.scapy_tab,
            height=3,
            font=("Menlo", 10),
            wrap="char",
        )
        self.scapy_text.grid(row=0, column=0, sticky="nsew")
        self.scapy_tab.grid_columnconfigure(0, weight=1)
        self.scapy_tab.grid_rowconfigure(0, weight=1)

        # 状态信息标签页
        self.status_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.status_tab, text="状态信息")

        self.status_tab.columnconfigure(0, weight=1)
        self.status_tab.rowconfigure(0, weight=1)

        self.status_info_text = tk.Text(
            self.status_tab,
            height=3,
            font=("Menlo", 10),
            wrap="none",
        )
        self.status_info_text.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        self.status_tab.grid_columnconfigure(0, weight=1)
        self.status_tab.grid_rowconfigure(0, weight=1)
        self.status_info_text.insert("1.0", "就绪\n报文长度: 0字节\n协议数量: 0")
        self.status_info_text.config(state="disabled")

        # 按钮区域
        button_frame = ttk.Frame(self.bottom_frame)
        button_frame.grid(row=1, column=0, sticky="ew", padx=0, pady=(5, 0))

        buttons = [
            ("生成报文", self._on_build_packet),
            ("复制报文", self._on_copy_packet),
            ("导出报文", self._on_export_packet),
            ("清空报文", self._on_clear),
            ("保存配置", self._on_save_config),
            ("加载配置", self._on_load_config),
        ]

        for text, command in buttons:
            ttk.Button(button_frame, text=text, command=command).pack(
                side="left",
                padx=2,
            )

    def _create_status_bar(self) -> None:
        """Create status bar."""
        self.status_bar = ttk.Label(
            self.root,
            text="就绪",
            relief=tk.SUNKEN,
            anchor="w",
            font=("Microsoft YaHei", 10),
        )
        self.status_bar.pack(side="bottom", fill="x")

    def _on_search_focus(self, event: tk.Event | None = None) -> None:
        """Handle search box focus."""
        if self.protocol_search.get() == "🔍 搜索协议...":
            self.protocol_search.delete(0, tk.END)

    def _filter_protocols(self, event: tk.Event | None = None) -> None:
        """Filter protocols based on search text."""
        search_text = self.protocol_search.get().lower()

        if search_text in ["", "🔍 搜索协议..."]:
            self._populate_protocol_tree()
            return

        for item in self.protocol_tree.get_children():
            self.protocol_tree.delete(item)

        for layer_name, protocols in self.protocols_by_layer.items():
            matching_protocols = [name for name in protocols.keys() if search_text in name.lower()]

            if matching_protocols:
                layer_node = self.protocol_tree.insert(
                    "",
                    "end",
                    text=layer_name,
                    open=True,
                )
                for protocol_name in matching_protocols:
                    self.protocol_tree.insert(
                        layer_node,
                        "end",
                        text=protocol_name,
                    )

    def _on_protocol_selected(self, event: tk.Event | None = None) -> None:
        """Handle protocol selection from tree."""
        selection = self.protocol_tree.selection()
        if not selection:
            return

        item = self.protocol_tree.item(selection[0])
        protocol_name = item["text"]

        if protocol_name in ["链路层", "网络层", "传输层", "隧道层"]:
            return

        for widget in self.field_frame.winfo_children():
            widget.destroy()
        self.field_entries.clear()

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

        self.current_protocol_name = protocol_name

    def _layout_fields(self, fields: list[tuple[str, str, str]]) -> None:
        """Layout fields dynamically."""
        n = len(fields)

        if n <= 4:
            for i, (label_text, key, default) in enumerate(fields):
                ttk.Label(self.field_frame, text=label_text).grid(
                    row=i, column=0, sticky="w", pady=3, padx=5
                )
                entry = ttk.Entry(self.field_frame)
                entry.insert(0, default)
                entry.grid(row=i, column=1, sticky="ew", pady=3, padx=5)
                self.field_entries[key] = entry
        else:
            mid = (n + 1) // 2
            for i, (label_text, key, default) in enumerate(fields[:mid]):
                ttk.Label(self.field_frame, text=label_text).grid(
                    row=i, column=0, sticky="w", pady=3, padx=5
                )
                entry = ttk.Entry(self.field_frame, width=20)
                entry.insert(0, default)
                entry.grid(row=i, column=1, sticky="ew", pady=3, padx=5)
                self.field_entries[key] = entry

            for i, (label_text, key, default) in enumerate(fields[mid:]):
                ttk.Label(self.field_frame, text=label_text).grid(
                    row=i, column=2, sticky="w", pady=3, padx=5
                )
                entry = ttk.Entry(self.field_frame, width=20)
                entry.insert(0, default)
                entry.grid(row=i, column=3, sticky="ew", pady=3, padx=5)
                self.field_entries[key] = entry

    def _create_ethernet_fields(self) -> None:
        """Create Ethernet protocol fields."""
        fields = [
            ("源MAC:", "src_mac", "00:00:00:00:00:01"),
            ("目的MAC:", "dst_mac", "00:00:00:00:00:02"),
            ("EtherType:", "ethertype", "0x0800"),
        ]
        self._layout_fields(fields)

    def _create_ip_fields(self) -> None:
        """Create IP protocol fields."""
        fields = [
            ("源IP:", "src", "192.168.1.1"),
            ("目的IP:", "dst", "192.168.1.2"),
            ("TTL:", "ttl", "64"),
        ]
        self._layout_fields(fields)

    def _create_tcp_fields(self) -> None:
        """Create TCP protocol fields."""
        fields = [
            ("源端口:", "sport", "1234"),
            ("目的端口:", "dport", "80"),
            ("序列号:", "seq", "0"),
            ("确认号:", "ack", "0"),
        ]
        self._layout_fields(fields)

    def _create_udp_fields(self) -> None:
        """Create UDP protocol fields."""
        fields = [
            ("源端口:", "sport", "53"),
            ("目的端口:", "dport", "53"),
        ]
        self._layout_fields(fields)

    def _create_vxlan_fields(self) -> None:
        """Create VXLAN protocol fields."""
        fields = [
            ("VNI:", "vni", "12345"),
            ("源UDP端口:", "src_port", "4789"),
            ("目的UDP端口:", "dst_port", "4789"),
            ("标志:", "flags", "0x08"),
        ]
        self._layout_fields(fields)

    def _on_add_protocol(self) -> None:
        """Handle add protocol action."""
        if not self.current_protocol_name:
            self.status_bar.config(text="请先选择一个协议")
            return

        protocol_name = self.current_protocol_name

        try:
            protocol: BaseProtocol | None = None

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
                self._update_preview()
                self._update_status_info()
                self.status_bar.config(text=f"已添加 {protocol_name}")

        except (ValueError, KeyError) as e:
            self.status_bar.config(text=f"添加失败: {e}")

    def _on_reset_fields(self) -> None:
        """Reset all field entries to default values."""
        if not self.current_protocol_name:
            return
        self._on_protocol_selected()
        self.status_bar.config(text="字段已重置为默认值")

    def _update_preview(self) -> None:
        """Update preview panels."""
        command = self.builder.get_scapy_command()
        self.scapy_text.delete("1.0", tk.END)
        self.scapy_text.insert("1.0", command)
        self._update_structure_tree()
        if self.builder.get_protocol_count() > 0:
            packet = self.builder.build_packet()
            self._update_hex_preview(packet)

    def _update_structure_tree(self) -> None:
        """Update structure tree with current protocols."""
        for item in self.structure_tree.get_children():
            self.structure_tree.delete(item)

        names = self.builder.get_protocol_names()
        for i, name in enumerate(names):
            # Store both index and name in values, but display only name
            self.structure_tree.insert(
                "",
                "end",
                text=f"{i+1}. {name}",
                values=(i, name),  # (index, display_name)
            )

    def _update_hex_preview(self, packet: bytes) -> None:
        """Update hex preview with aligned bytes using tabs."""
        self.hex_text.delete("1.0", tk.END)
        lines = []
        for i in range(0, len(packet), 16):
            chunk = packet[i : i + 16]
            # Use tabs for perfect alignment regardless of character width
            hex_parts = [f"{b:02X}" for b in chunk]
            hex_str = " ".join(hex_parts)
            lines.append(f"{i:04X}:\t{hex_str}")
        self.hex_text.insert("1.0", "\n".join(lines))

    def _update_status_info(self) -> None:
        """Update status information tab."""
        self.status_info_text.config(state="normal")
        self.status_info_text.delete("1.0", tk.END)
        packet_len = self.builder.get_packet_length()
        protocol_count = self.builder.get_protocol_count()
        info = f"就绪\n报文长度: {packet_len} 字节\n协议数量: {protocol_count}"
        self.status_info_text.insert("1.0", info)
        self.status_info_text.config(state="disabled")

    def _show_tree_context_menu(self, event: tk.Event) -> None:
        """Show context menu for structure tree."""
        item = self.structure_tree.identify_row(event.y)
        if item:
            self.structure_tree.selection_set(item)
            menu = tk.Menu(self.root, tearoff=0)
            menu.add_command(label="删除", command=self._on_delete_from_tree)
            menu.add_command(label="上移", command=self._on_move_up)
            menu.add_command(label="下移", command=self._on_move_down)
            menu.post(event.x_root, event.y_root)

    def _on_delete_from_tree(self) -> None:
        """Delete selected protocol from tree."""
        selection = self.structure_tree.selection()
        if not selection:
            return
        item = self.structure_tree.item(selection[0])
        values = item.get("values", [])
        if len(values) >= 2:
            index = int(values[0])  # Use index for precise identification
            protocol_name = values[1]  # Display name
            try:
                self.builder.remove_protocol_by_index(index)
                self._update_preview()
                self._update_status_info()
                self.status_bar.config(text=f"已删除 {protocol_name}")
            except ValueError:
                pass

    def _on_move_up(self) -> None:
        """Move protocol up in the list."""
        selection = self.structure_tree.selection()
        if not selection:
            return
        item = self.structure_tree.item(selection[0])
        values = item.get("values", [])
        if len(values) >= 2:
            index = int(values[0])  # Use index for precise identification
            protocol_name = values[1]  # Display name
            try:
                self.builder.move_protocol_by_index(index, -1)
                self._update_preview()
                self._update_status_info()
                self.status_bar.config(text=f"已将 {protocol_name} 上移")
            except ValueError as e:
                self.status_bar.config(text=str(e))

    def _on_move_down(self) -> None:
        """Move protocol down in the list."""
        selection = self.structure_tree.selection()
        if not selection:
            return
        item = self.structure_tree.item(selection[0])
        values = item.get("values", [])
        if len(values) >= 2:
            index = int(values[0])  # Use index for precise identification
            protocol_name = values[1]  # Display name
            try:
                self.builder.move_protocol_by_index(index, 1)
                self._update_preview()
                self._update_status_info()
                self.status_bar.config(text=f"已将 {protocol_name} 下移")
            except ValueError as e:
                self.status_bar.config(text=str(e))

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
        hex_str = packet.hex()
        self.root.clipboard_clear()
        self.root.clipboard_append(hex_str)
        self.status_bar.config(text="报文已复制到剪贴板")

    def _on_export_packet(self) -> None:
        """Handle export packet action."""
        self.status_bar.config(text="导出功能待实现")

    def _on_clear(self) -> None:
        """Handle clear action."""
        self.builder.clear()
        self.structure_tree.delete(*self.structure_tree.get_children())
        self.hex_text.delete("1.0", tk.END)
        self.scapy_text.delete("1.0", tk.END)
        self._update_status_info()
        self.status_bar.config(text="已清空")

    def _on_save_config(self) -> None:
        """Handle save config action."""
        self.status_bar.config(text="保存配置功能待实现")

    def _on_load_config(self) -> None:
        """Handle load config action."""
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
            "PktGen - 报文构造工具 v2.0\n\n"
            "全新布局设计\n"
            "使用 Python + Tkinter 开发\n"
            "支持 VXLAN、GRE、IP-in-IP 隧道协议",
        )

    def _on_field_mousewheel(self, event: tk.Event) -> None:
        """Handle mouse wheel scrolling for field canvas."""
        if self._scroll_enabled:
            self.field_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
