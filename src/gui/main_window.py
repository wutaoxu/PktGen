"""Main window implementation for PktGen - v3.0 Layout (Refactored)."""

import tkinter as tk
from tkinter import messagebox, ttk

from src.core.action_history import ActionHistory
from src.core.packet import PacketBuilder
from src.core.protocol.base_protocol import BaseProtocol
from src.core.protocol.ethernet import (
    EthernetProtocol,
    IPProtocol,
    TCPProtocol,
    UDPProtocol,
)
from src.core.protocol.vxlan import VXLANProtocol
from src.core.protocol.validator import ProtocolValidator
from src.gui.drag_manager import DragManager
from src.gui.field_generator import FieldGenerator
from src.gui.template_manager import TemplateManager
from src.gui.widgets.protocol_selector import ProtocolSelector


class MainWindow:
    """Main application window with v3.0 layout."""

    def __init__(self, root: tk.Tk) -> None:
        """Initialize main window.

        Args:
            root: Tkinter root window.
        """
        self.root = root
        self.builder = PacketBuilder()
        self.current_protocol_name: str = ""
        
        # Field generator
        self.field_generator = FieldGenerator(config_dir='src/config')
        self.field_widgets: dict = {}
        
        # Action history for undo/redo
        self.action_history = ActionHistory(max_history=20)
        
        # Template manager
        self.template_manager = TemplateManager()
        
        # Drag manager for protocol reordering
        self.drag_manager = None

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

        # 编辑菜单
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="编辑", menu=edit_menu)
        edit_menu.add_command(label="撤销", command=self._on_undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="重做", command=self._on_redo, accelerator="Ctrl+Shift+Z")
        edit_menu.add_separator()
        edit_menu.add_command(label="清空", command=self._on_clear)

        # 模板菜单
        template_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="模板", menu=template_menu)
        self._populate_template_menu(template_menu)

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

        # 3. 上方区域 - 字段配置区（全宽）
        self.field_config_frame = ttk.Frame(self.main_paned)
        self.main_paned.add(self.field_config_frame, weight=3)
        
        # 配置字段配置区
        self.field_config_frame.columnconfigure(0, weight=1)
        self.field_config_frame.rowconfigure(0, weight=1)

        # 4. 中间区域 - 协议预览+十六进制（水平分割）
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
        self._create_field_config_panel()
        self._create_preview_panel()
        self._create_bottom_panel()

        # 7. 设置初始分割位置
        self.root.after(100, self._set_initial_sash_positions)

        # 8. 绑定窗口大小改变事件
        self.root.bind("<Configure>", self._on_window_configure)

        # 9. 绑定键盘快捷键
        self.root.bind("<Control-z>", lambda e: self._on_undo())
        self.root.bind("<Control-Z>", lambda e: self._on_redo())  # Ctrl+Shift+Z
        self.root.bind("<Control-f>", lambda e: self.protocol_selector.focus_search())
        self.root.bind("<Escape>", lambda e: self.protocol_selector.hide_dropdown())
        self.root.bind("<Delete>", lambda e: self._on_delete_from_tree())

    def _on_window_configure(self, event: tk.Event | None = None) -> None:
        """Handle window resize to sync panel widths."""
        if event and event.widget == self.root:
            self._sync_panel_widths()

    def _sync_panel_widths(self) -> None:
        """Sync preview panel width."""
        try:
            preview_width = self.preview_paned.winfo_width()
            if preview_width > 0:
                # 预览区分割条在中间位置
                self.preview_paned.sashpos(0, preview_width // 2)
        except tk.TclError:
            pass

    def _set_initial_sash_positions(self) -> None:
        """Set initial sash positions after window is rendered."""
        try:
            self.root.update_idletasks()
            preview_width = self.preview_paned.winfo_width()
            if preview_width > 100:
                self.preview_paned.sashpos(0, preview_width // 2)
            else:
                # 宽度还未计算好，稍后重试
                self.root.after(100, self._set_initial_sash_positions)
        except tk.TclError:
            pass

    def _on_canvas_configure(self, event: tk.Event | None = None) -> None:
        """Handle canvas resize."""
        width = self.field_canvas.winfo_width()
        self.field_canvas.itemconfig(self.canvas_window, width=width)

    def _on_field_mousewheel(self, event: tk.Event) -> None:
        """Handle mouse wheel scrolling for field canvas."""
        if self._scroll_enabled:
            self.field_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _create_field_config_panel(self) -> None:
        """Create field configuration panel with scrolling and dynamic layout."""
        panel = ttk.LabelFrame(self.field_config_frame, text="字段配置区", padding="0")
        panel.pack(fill="both", expand=True)
        
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(0, weight=1)
        panel.rowconfigure(1, weight=0)

        # Canvas区域用于滚动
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
        self.field_content_frame = ttk.Frame(self.field_canvas)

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

        self.field_content_frame.bind("<Configure>", update_scrollregion)

        self.canvas_window = self.field_canvas.create_window(
            (0, 0),
            window=self.field_content_frame,
            anchor="nw",
        )

        self.field_canvas.bind("<Configure>", self._on_canvas_configure)
        self.field_canvas.bind("<MouseWheel>", self._on_field_mousewheel)

        self.field_canvas.configure(yscrollcommand=self.scrollbar.set)

        self.field_canvas.grid(row=0, column=0, sticky="nsew")
        # 初始隐藏滚动条
        self.scrollbar.grid(row=0, column=1, sticky="ns")
        self.scrollbar.grid_remove()

        # 初始提示
        self.field_hint_label = ttk.Label(
            self.field_content_frame,
            text="请从下方协议结构预览区选择协议",
            font=("Microsoft YaHei", 12),
            foreground="gray"
        )
        self.field_hint_label.pack(pady=50)

        # 按钮区
        button_frame = ttk.Frame(panel)
        button_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=(0, 5))
        button_frame.grid_propagate(False)
        button_frame.configure(height=45)

        self.add_protocol_btn = ttk.Button(
            button_frame,
            text="➕ 添加协议",
            command=self._on_add_protocol,
            state="disabled"
        )
        self.add_protocol_btn.pack(side="left", padx=(0, 5))

        self.reset_fields_btn = ttk.Button(
            button_frame,
            text="🔄 重置字段",
            command=self._on_reset_fields,
            state="disabled"
        )
        self.reset_fields_btn.pack(side="left")

    def _create_preview_panel(self) -> None:
        """Create preview panel with protocol selector and structure tree."""
        # 左栏 - 协议结构预览（含选择器）
        left_frame = ttk.LabelFrame(
            self.preview_paned,
            text="协议结构预览",
            padding="0",
        )
        self.preview_paned.add(left_frame, weight=1)

        left_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(0, weight=0)  # Protocol selector
        left_frame.rowconfigure(1, weight=1)  # Tree

        # 协议选择器
        self.protocol_selector = ProtocolSelector(
            left_frame,
            self.protocols_by_layer,
            on_select_callback=self._on_protocol_selected,
            config_dir='src/config'
        )
        self.protocol_selector.grid(row=0, column=0, sticky="ew", padx=5, pady=5)

        # 结构树
        tree_frame = ttk.Frame(left_frame)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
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
        
        # Initialize drag manager for protocol reordering
        self.drag_manager = DragManager(
            self.structure_tree,
            on_drag_complete=self._on_drag_complete
        )
        self.drag_manager.enable_drag_drop()

        # 右栏 - 十六进制预览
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

    def _on_protocol_selected(self, protocol_name: str) -> None:
        """Handle protocol selection from selector."""
        self.current_protocol_name = protocol_name
        
        # Hide hint, show fields
        self.field_hint_label.pack_forget()
        
        # Clear existing field widgets
        for widget in self.field_content_frame.winfo_children():
            widget.destroy()
        
        # Generate fields dynamically
        self.field_widgets = self.field_generator.generate_fields(
            protocol_name, 
            self.field_content_frame
        )
        
        # Enable buttons
        self.add_protocol_btn.configure(state="normal")
        self.reset_fields_btn.configure(state="normal")
        
        self.status_bar.config(text=f"已选择 {protocol_name}，请配置字段")

    def _on_add_protocol(self) -> None:
        """Handle add protocol action."""
        if not self.current_protocol_name:
            self.status_bar.config(text="请先选择一个协议")
            return

        protocol_name = self.current_protocol_name

        try:
            # Collect field values
            field_values = self.field_generator.collect_values()
            
            protocol: BaseProtocol | None = None

            if protocol_name == "Ethernet":
                protocol = EthernetProtocol(**field_values)
            elif protocol_name == "IP":
                protocol = IPProtocol(**field_values)
            elif protocol_name == "TCP":
                protocol = TCPProtocol(**field_values)
            elif protocol_name == "UDP":
                protocol = UDPProtocol(**field_values)
            elif protocol_name == "VXLAN":
                protocol = VXLANProtocol(**field_values)

            if protocol:
                # Validate protocol before adding
                current_names = self.builder.get_protocol_names()
                is_valid, error_msg = ProtocolValidator.validate_add(current_names, protocol_name)
                
                if not is_valid:
                    self.status_bar.config(text=f"验证失败: {error_msg}")
                    return
                
                # Record action for undo
                self.action_history.add_action(
                    'add',
                    protocol_name,
                    field_values,
                    len(current_names)
                )
                
                self.builder.add_protocol(protocol)
                self._update_preview()
                self._update_status_info()
                self.status_bar.config(text=f"已添加 {protocol_name}")
                
                # Add to recent
                self.protocol_selector.add_to_recent(protocol_name)
                
                # Clear field configuration
                self._clear_field_configuration()

        except (ValueError, KeyError) as e:
            self.status_bar.config(text=f"添加失败: {e}")

    def _on_reset_fields(self) -> None:
        """Reset all field entries to default values."""
        if not self.current_protocol_name:
            return
        self.field_generator.reset_to_defaults(self.current_protocol_name)
        self.status_bar.config(text="字段已重置为默认值")

    def _clear_field_configuration(self) -> None:
        """Clear field configuration panel."""
        self.current_protocol_name = ""
        self.field_widgets.clear()
        
        for widget in self.field_content_frame.winfo_children():
            widget.destroy()
        
        self.field_hint_label = ttk.Label(
            self.field_content_frame,
            text="请从下方协议结构预览区选择协议",
            font=("Microsoft YaHei", 12),
            foreground="gray"
        )
        self.field_hint_label.pack(pady=50)
        
        self.add_protocol_btn.configure(state="disabled")
        self.reset_fields_btn.configure(state="disabled")

    def _update_preview(self) -> None:
        """Update preview panels."""
        command = self.builder.get_scapy_command()
        self.scapy_text.delete("1.0", tk.END)
        self.scapy_text.insert("1.0", command)
        self._update_structure_tree()
        if self.builder.get_protocol_count() > 0:
            # Use Scapy to build packet for consistent hex preview
            packet = self._build_packet_with_scapy()
            if packet:
                self._update_hex_preview(packet)

    def _build_packet_with_scapy(self) -> bytes | None:
        """Build packet using Scapy for accurate hex preview.
        
        Returns:
            Packet bytes or None if Scapy execution fails.
        """
        try:
            from scapy.all import Ether, IP, TCP, UDP
            
            # Build packet layer by layer
            scapy_layers = []
            for protocol in self.builder.protocols:
                layer = None
                kwargs = {}
                
                for k, v in protocol.fields.items():
                    # Skip empty strings (auto-calculated fields)
                    if v == "":
                        continue
                    
                    # Convert numeric fields to int
                    if k in ["type", "ttl", "len", "chksum", "sport", "dport", "seq", "ack"]:
                        try:
                            # Handle hex values (0x prefix) and decimal
                            if isinstance(v, str):
                                v = int(v, 0)
                            else:
                                v = int(v)
                        except (ValueError, TypeError):
                            # If conversion fails, skip this field
                            continue
                    
                    kwargs[k] = v
                
                if protocol.name == "Ethernet":
                    layer = Ether(**kwargs)
                elif protocol.name == "IP":
                    layer = IP(**kwargs)
                elif protocol.name == "TCP":
                    layer = TCP(**kwargs)
                elif protocol.name == "UDP":
                    layer = UDP(**kwargs)
                
                if layer:
                    scapy_layers.append(layer)
            
            if scapy_layers:
                packet = scapy_layers[0]
                for layer in scapy_layers[1:]:
                    packet = packet / layer
                return bytes(packet)
            return None
        except Exception as e:
            # Fall back to custom build if Scapy fails
            print(f"Scapy build error: {e}")
            return self.builder.build_packet()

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

    def _on_drag_complete(self, from_index: int, to_index: int) -> None:
        """Handle drag and drop completion."""
        try:
            # Record the action for undo
            protocol_name = self.builder.protocols[from_index].name
            self.action_history.add_action(
                'move',
                protocol_name,
                {'from_index': from_index, 'to_index': to_index},
                from_index
            )
            
            # Perform the move
            direction = 1 if to_index > from_index else -1
            steps = abs(to_index - from_index)
            for _ in range(steps):
                self.builder.move_protocol_by_index(from_index, direction)
                from_index += direction
            
            self._update_preview()
            self._update_status_info()
            self.status_bar.config(text=f"已移动协议到位置 {to_index + 1}")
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
        self._clear_field_configuration()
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
            "PktGen - 报文构造工具 v3.0\n\n"
            "全新重构布局\n"
            "使用 Python + Tkinter 开发\n"
            "支持 VXLAN、GRE、IP-in-IP 隧道协议",
        )

    def _on_undo(self) -> None:
        """Handle undo action."""
        if not self.action_history.can_undo():
            self.status_bar.config(text="没有可撤销的操作")
            return
        
        action = self.action_history.undo()
        if action:
            # Reverse the action
            if action.action_type == 'add':
                # Remove the added protocol
                self.builder.remove_protocol_by_index(action.index)
            elif action.action_type == 'remove':
                # Re-add the removed protocol
                protocol = self._create_protocol_from_data(
                    action.protocol_name, 
                    action.protocol_data
                )
                if protocol:
                    # Insert at original position
                    self.builder.protocols.insert(action.index, protocol)
            elif action.action_type == 'move':
                # Move back
                direction = 1 if action.index > action.protocol_data.get('to_index', 0) else -1
                self.builder.move_protocol_by_index(action.index, direction)
            elif action.action_type == 'clear':
                # Restore all protocols
                for proto_data in action.protocol_data.get('protocols', []):
                    protocol = self._create_protocol_from_data(
                        proto_data['name'],
                        proto_data['fields']
                    )
                    if protocol:
                        self.builder.add_protocol(protocol)
            
            self._update_preview()
            self._update_status_info()
            desc = self.action_history.get_undo_description()
            self.status_bar.config(text=f"已撤销: {desc}")

    def _on_redo(self) -> None:
        """Handle redo action."""
        if not self.action_history.can_redo():
            self.status_bar.config(text="没有可重做的操作")
            return
        
        action = self.action_history.redo()
        if action:
            # Re-apply the action
            if action.action_type == 'add':
                protocol = self._create_protocol_from_data(
                    action.protocol_name,
                    action.protocol_data
                )
                if protocol:
                    self.builder.add_protocol(protocol)
            elif action.action_type == 'remove':
                self.builder.remove_protocol_by_index(action.index)
            elif action.action_type == 'move':
                direction = action.protocol_data.get('direction', 1)
                self.builder.move_protocol_by_index(action.index, direction)
            elif action.action_type == 'clear':
                self.builder.clear()
            
            self._update_preview()
            self._update_status_info()
            desc = self.action_history.get_redo_description()
            self.status_bar.config(text=f"已重做: {desc}")

    def _create_protocol_from_data(self, name: str, fields: dict):
        """Create protocol instance from saved data."""
        protocol_map = {
            'Ethernet': EthernetProtocol,
            'IP': IPProtocol,
            'TCP': TCPProtocol,
            'UDP': UDPProtocol,
            'VXLAN': VXLANProtocol,
        }
        
        protocol_class = protocol_map.get(name)
        if protocol_class:
            try:
                return protocol_class(**fields)
            except Exception as e:
                print(f"Error creating {name}: {e}")
        return None

    def _populate_template_menu(self, menu: tk.Menu) -> None:
        """Populate template menu with available templates."""
        templates = self.template_manager.get_all_templates()
        
        # Group by category
        categories = {}
        for template in templates:
            cat = template.get('category', '未分类')
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(template)
        
        # Add templates by category
        for category in sorted(categories.keys()):
            cat_menu = tk.Menu(menu, tearoff=0)
            menu.add_cascade(label=category, menu=cat_menu)
            
            for template in categories[category]:
                cat_menu.add_command(
                    label=template.get('name', 'Unknown'),
                    command=lambda t=template: self._apply_template(t)
                )

    def _apply_template(self, template: dict) -> None:
        """Apply a template to the current packet."""
        template_id = template.get('id')
        if not template_id:
            return
        
        # Confirm with user
        if self.builder.get_protocol_count() > 0:
            if not messagebox.askyesno(
                "应用模板",
                "当前报文将被清空并应用新模板。是否继续？"
            ):
                return
        
        # Save current state for undo
        self._record_clear_action()
        
        # Apply template
        success = self.template_manager.apply_template(template_id, self.builder)
        
        if success:
            self._update_preview()
            self._update_status_info()
            self.status_bar.config(text=f"已应用模板: {template.get('name')}")
        else:
            self.status_bar.config(text="应用模板失败")

    def _record_clear_action(self) -> None:
        """Record clear action for undo."""
        # Save current protocols
        protocols_data = []
        for protocol in self.builder.protocols:
            # Get protocol fields from its __dict__
            fields = {k: v for k, v in protocol.__dict__.items() if not k.startswith('_')}
            protocols_data.append({
                'name': protocol.name,
                'fields': fields
            })
        
        self.action_history.add_action(
            'clear',
            'all',
            {'protocols': protocols_data},
            0
        )

    def _on_copy_protocol(self) -> None:
        """Copy selected protocol."""
        selection = self.structure_tree.selection()
        if not selection:
            self.status_bar.config(text="请先选择一个协议")
            return
        
        item = self.structure_tree.item(selection[0])
        values = item.get("values", [])
        if len(values) < 2:
            return
        
        index = int(values[0])
        protocol_name = values[1]
        
        # Get protocol data
        if index < len(self.builder.protocols):
            protocol = self.builder.protocols[index]
            # Get protocol fields from its __dict__
            fields = {k: v for k, v in protocol.__dict__.items() if not k.startswith('_')}
            
            # Create copy
            copied_protocol = self._create_protocol_from_data(protocol_name, fields)
            if copied_protocol:
                # Record action
                self.action_history.add_action(
                    'add',
                    protocol_name,
                    fields,
                    index + 1
                )
                
                # Insert after original
                self.builder.protocols.insert(index + 1, copied_protocol)
                self._update_preview()
                self._update_status_info()
                self.status_bar.config(text=f"已复制 {protocol_name}")
