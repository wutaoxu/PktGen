# PktGen 项目开发计划 - 详细版

## 1. 项目概述

### 1.1 项目背景
构建一个Python GUI报文构造工具，通过逐层添加报文头和payload的方式构造报文，支持生成对应的Scapy构造命令，提供报文预览、复制等功能。支持多种网络协议，特别是隧道协议（VXLAN、GRE、IP-in-IP），并允许对报文头中各字段进行自定义。

### 1.2 技术栈选择
- **GUI框架**: Tkinter（Python内置，零第三方依赖）
- **报文处理**: Scapy（网络报文处理库）
- **架构模式**: 前后端分离（MVC模式）
- **开发流程**: TDD（测试驱动开发）
- **版本控制**: Git + Git Flow
- **代码质量**: 静态检查优先（flake8 + black + isort + mypy + bandit）
- **CI/CD**: GitHub Actions

### 1.3 项目目标
- 支持Ethernet、IP、TCP、UDP、HTTP等基础协议
- 支持VXLAN、GRE、IP-in-IP隧道协议（VXLAN最高优先级）
- 实现2层嵌套深度限制
- 简化隧道配置界面
- 优化大型报文（>100MB）处理
- 提供完整的Scapy命令生成
- 实现报文预览、复制、导出功能
- 零第三方GUI依赖

#### GUI v2.0 重构目标（已完成）
- **布局架构**: 采用PanedWindow实现可拖拽分隔布局
- **空间优化**: 字段配置区空间增加51%（权重3:2:1）
- **响应式设计**: 完全自适应窗口大小变化
- **交互优化**: 
  - 协议选择：Treeview树形+搜索框
  - 字段配置：Canvas滚动+智能双列布局
  - 报文预览：左右分栏对照显示
- **组件升级**: 所有区域添加滚动条支持，支持溢出处理

### 1.4 非功能性需求
- **性能**: 支持大型报文（>100MB）构造和预览
- **可靠性**: 测试覆盖率≥90%，零静态检查错误
- **可维护性**: 代码模块化，遵循PEP8规范
- **可扩展性**: 接口设计方便后续支持更多协议

## 2. 项目架构设计

### 2.1 整体架构
```
+----------------------------------+
|           GUI Layer              |
|  (Tkinter - Frontend)            |
+----------------------------------+
              ↓
+----------------------------------+
|        Controller Layer          |
|  (Business Logic Coordination)   |
+----------------------------------+
              ↓
+----------------------------------+
|          Core Layer              |
|  (Packet Construction)           |
|  ├── Packet Builder              |
|  ├── Protocol Manager            |
|  ├── Scapy Integration           |
|  └── Tunnel Handler              |
+----------------------------------+
              ↓
+----------------------------------+
|       Protocol Layer             |
|  ├── Base Protocol               |
|  ├── Ethernet                    |
|  ├── IP                          |
|  ├── TCP/UDP                     |
|  ├── VXLAN (Priority)            |
|  ├── GRE                         |
|  └── IP-in-IP                    |
+----------------------------------+
```

### 2.2 目录结构
```
PktGen/
├── src/
│   ├── __init__.py
│   ├── main.py                   # 主应用入口
│   ├── gui/                      # GUI层
│   │   ├── __init__.py
│   │   ├── main_window.py        # 主窗口
│   │   ├── packet_builder.py     # 报文构建器界面
│   │   ├── preview_panel.py      # 预览面板
│   │   ├── tunnel_config.py      # 隧道配置界面
│   │   └── controller.py         # 控制器
│   ├── core/                     # 核心业务层
│   │   ├── __init__.py
│   │   ├── packet.py             # 报文核心类
│   │   ├── scapy_wrapper.py      # Scapy集成
│   │   ├── tunnel_manager.py     # 隧道管理器
│   │   ├── protocol/             # 协议模块
│   │   │   ├── __init__.py
│   │   │   ├── base_protocol.py  # 协议基类
│   │   │   ├── ethernet.py
│   │   │   ├── ip.py
│   │   │   ├── tcp.py
│   │   │   ├── udp.py
│   │   │   ├── vxlan.py          # VXLAN协议（最高优先级）
│   │   │   ├── gre.py            # GRE协议
│   │   │   └── ip_in_ip.py       # IP-in-IP协议
│   │   └── utils/                # 工具模块
│   │       ├── __init__.py
│   │       ├── clipboard.py      # 剪贴板功能
│   │       ├── logger.py         # 日志工具
│   │       └── large_packet_handler.py  # 大型报文处理
│   └── tests/                    # 测试模块
│       ├── __init__.py
│       ├── conftest.py           # pytest配置
│       ├── test_packet.py
│       ├── test_scapy_wrapper.py
│       ├── test_tunnel_manager.py
│       ├── test_protocol/
│       │   ├── __init__.py
│       │   ├── test_base_protocol.py
│       │   ├── test_vxlan.py
│       │   ├── test_gre.py
│       │   └── test_ip_in_ip.py
│       ├── test_gui/
│       │   ├── __init__.py
│       │   ├── test_main_window.py
│       │   └── test_controller.py
│       └── test_utils/
│           ├── __init__.py
│           └── test_large_packet_handler.py
├── docs/                         # 项目文档
│   ├── README.md
│   ├── DEVELOPMENT_PLAN.md
│   ├── API_REFERENCE.md
│   └── USER_GUIDE.md
├── requirements.txt              # 生产依赖
├── requirements-dev.txt          # 开发依赖
├── pyproject.toml               # 项目配置
├── Makefile                     # 构建脚本
├── .gitignore                   # Git忽略文件
└── .github/
    └── workflows/
        └── ci.yml               # CI/CD配置
```

## 3. 开发流程（TDD + Git + 静态检查）

### 3.1 TDD开发周期
1. **编写测试**（红）：编写失败的测试用例
2. **静态检查**：运行所有静态检查工具
3. **实现功能**（绿）：编写使测试通过的最简代码
4. **运行测试**：确保所有测试通过
5. **重构优化**：改进代码质量，保持测试通过
6. **Git提交**：提交代码到版本控制

### 3.2 Git工作流（Git Flow）

#### 分支策略
```
main (生产分支)
  ↑
develop (开发主分支)
  ↑
feature/vxlan-support (功能分支)
  ↑
feature/gre-support (功能分支)
```

#### 分支命名规范
- `feature/<功能名>` - 新功能开发
- `bugfix/<问题描述>` - Bug修复
- `hotfix/<紧急修复>` - 紧急修复
- `docs/<文档更新>` - 文档更新

#### 提交信息规范（Angular规范）
```
<type>(<scope>): <subject>

<body>

<footer>
```

**类型说明**:
- `feat`: 新功能
- `fix`: Bug修复
- `docs`: 文档更新
- `style`: 代码风格（不影响代码运行）
- `refactor`: 代码重构
- `test`: 测试相关
- `chore`: 构建或辅助工具变更

**示例**:
```
feat(vxlan): 添加VXLAN协议支持

实现VXLAN协议类，支持VNI配置和报文封装。
支持UDP端口配置，默认4789。

Closes #123
```

### 3.3 静态检查执行顺序
1. **代码格式化检查**: `black --check src/ && isort --check-only src/`
2. **语法和风格检查**: `flake8 src/`
3. **类型检查**: `mypy src/`
4. **安全检查**: `bandit -r src/`
5. **质量分析**: `pylint src/`

### 3.4 测试执行流程
1. **单元测试**: `pytest src/tests/test_unit/`
2. **集成测试**: `pytest src/tests/test_integration/`
3. **覆盖率检查**: `pytest --cov=src --cov-report=html`
4. **性能测试**: `pytest --benchmark src/tests/test_performance.py`

### 3.5 提交前检查流程
```bash
# 1. 代码格式化检查
black --check src/
isort --check-only src/

# 2. 静态检查
flake8 src/
mypy src/
bandit -r src/

# 3. 单元测试
pytest src/tests/test_unit/

# 4. Git提交
git add .
git commit -m "feat(vxlan): 添加VXLAN协议支持"

# 5. 推送前检查
pytest src/tests/test_integration/
git push origin feature/vxlan-support
```

## 4. 功能模块详细设计

### 4.1 报文构造核心类

#### 4.1.1 PacketBuilder类
```python
class PacketBuilder:
    """报文构建器核心类"""
    
    def __init__(self):
        self.protocols = []
        self.tunnel_depth = 0
        self.max_tunnel_depth = 2
    
    def add_protocol(self, protocol: BaseProtocol):
        """添加协议到报文结构"""
        # 检查隧道深度
        if isinstance(protocol, TunnelProtocol):
            if self.tunnel_depth >= self.max_tunnel_depth:
                raise DepthLimitError("已达到最大嵌套深度")
            self.tunnel_depth += 1
        
        self.protocols.append(protocol)
    
    def remove_protocol(self, protocol_name: str):
        """从报文结构中移除协议"""
        for i, protocol in enumerate(self.protocols):
            if protocol.name == protocol_name:
                if isinstance(protocol, TunnelProtocol):
                    self.tunnel_depth -= 1
                self.protocols.pop(i)
                return
        raise ValueError(f"协议 {protocol_name} 未找到")
    
    def build_packet(self) -> bytes:
        """构建最终报文"""
        packet_data = b''
        for protocol in reversed(self.protocols):
            packet_data = protocol.encapsulate(packet_data)
        return packet_data
    
    def get_scapy_command(self) -> str:
        """生成Scapy构造命令"""
        commands = [p.to_scapy_command() for p in self.protocols]
        return '/'.join(commands)
    
    def validate_structure(self) -> bool:
        """验证报文结构合法性"""
        # 检查协议顺序
        # 检查嵌套深度
        # 检查协议兼容性
        pass
```

#### 4.1.2 TunnelManager类
```python
class TunnelManager:
    """隧道管理器"""
    
    def __init__(self, max_depth: int = 2):
        self.max_depth = max_depth
        self.current_depth = 0
    
    def can_add_tunnel(self) -> bool:
        """检查是否可以添加隧道协议"""
        return self.current_depth < self.max_depth
    
    def add_tunnel(self, tunnel_protocol: TunnelProtocol):
        """添加隧道协议"""
        if not self.can_add_tunnel():
            raise DepthLimitError(f"已达到最大嵌套深度 {self.max_depth}")
        self.current_depth += 1
    
    def remove_tunnel(self):
        """移除隧道协议"""
        if self.current_depth > 0:
            self.current_depth -= 1
```

### 4.2 协议模块设计

#### 4.2.1 协议基类
```python
from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseProtocol(ABC):
    """协议基类"""
    
    def __init__(self, name: str, fields: Dict[str, Any] = None):
        self.name = name
        self.fields = fields or {}
    
    @abstractmethod
    def validate_fields(self) -> bool:
        """验证字段有效性"""
        pass
    
    @abstractmethod
    def to_scapy_command(self) -> str:
        """生成Scapy构造命令"""
        pass
    
    @abstractmethod
    def encapsulate(self, data: bytes) -> bytes:
        """封装数据"""
        pass
    
    def get_fields(self) -> Dict[str, Any]:
        """获取协议字段"""
        return self.fields
    
    def set_field(self, field_name: str, value: Any):
        """设置协议字段"""
        self.fields[field_name] = value
```

#### 4.2.2 VXLAN协议类（最高优先级）
```python
class VXLANProtocol(BaseProtocol, TunnelProtocol):
    """VXLAN协议实现"""
    
    DEFAULT_UDP_PORT = 4789
    
    def __init__(self, vni: int = 0, src_port: int = None, dst_port: int = None):
        super().__init__('VXLAN', {
            'vni': vni,
            'src_port': src_port or self.DEFAULT_UDP_PORT,
            'dst_port': dst_port or self.DEFAULT_UDP_PORT,
            'flags': 0x08,  # I flag set
            'reserved': 0
        })
        self.inner_protocol = None
    
    def validate_fields(self) -> bool:
        """验证VXLAN字段"""
        vni = self.fields.get('vni', 0)
        if not (0 <= vni <= 0xFFFFFF):
            raise ValueError("VNI必须在0-16777215范围内")
        return True
    
    def to_scapy_command(self) -> str:
        """生成VXLAN Scapy命令"""
        return f"VXLAN(vni={self.fields['vni']}, flags={self.fields['flags']})"
    
    def encapsulate(self, data: bytes) -> bytes:
        """VXLAN封装"""
        # 构建VXLAN头部
        header = self._build_header()
        return header + data
    
    def _build_header(self) -> bytes:
        """构建VXLAN头部"""
        flags = self.fields['flags']
        reserved = self.fields['reserved']
        vni = self.fields['vni']
        return bytes([flags, reserved, reserved, reserved,
                      (vni >> 16) & 0xFF, (vni >> 8) & 0xFF, vni & 0xFF, reserved])
```

#### 4.2.3 GRE协议类
```python
class GREProtocol(BaseProtocol, TunnelProtocol):
    """GRE协议实现"""
    
    PROTOCOL_TYPES = {
        'IP': 0x0800,
        'IPV6': 0x86DD
    }
    
    def __init__(self, protocol_type: str = 'IP'):
        super().__init__('GRE', {
            'protocol_type': self.PROTOCOL_TYPES.get(protocol_type, 0x0800),
            'checksum': None,
            'key': None,
            'sequence': None
        })
        self.inner_protocol = None
    
    def validate_fields(self) -> bool:
        """验证GRE字段"""
        protocol_type = self.fields.get('protocol_type')
        if protocol_type not in self.PROTOCOL_TYPES.values():
            raise ValueError(f"不支持的协议类型: {protocol_type}")
        return True
    
    def to_scapy_command(self) -> str:
        """生成GRE Scapy命令"""
        return f"GRE(proto={self.fields['protocol_type']})"
```

#### 4.2.4 IP-in-IP协议类
```python
class IPinIPProtocol(BaseProtocol, TunnelProtocol):
    """IP-in-IP协议实现"""
    
    def __init__(self, inner_protocol: str = 'IP'):
        super().__init__('IP-in-IP', {
            'protocol': 4,  # IP协议号
            'inner_protocol': inner_protocol
        })
    
    def validate_fields(self) -> bool:
        """验证IP-in-IP字段"""
        protocol = self.fields.get('protocol')
        if protocol != 4:
            raise ValueError("IP-in-IP协议号必须为4")
        return True
    
    def to_scapy_command(self) -> str:
        """生成IP-in-IP Scapy命令"""
        return "IP()"  # IP封装IP
```

### 4.3 GUI界面设计（v2.0 - 已重构）

#### 4.3.1 布局架构对比

**旧布局（v1.0）问题：**
- 操作控制区占用宝贵空间，功能重复
- 报文预览区上下堆叠，信息密度低
- pack/grid混用，布局复杂
- 权重配置不完整，自适应能力差

**新布局（v2.0）改进：**
- ✅ 移除独立操作区，节省空间
- ✅ 两栏上方区域，字段配置区更宽
- ✅ PanedWindow支持拖拽调整
- ✅ 报文预览左右分栏，对比更直观
- ✅ 统一使用grid+PanedWindow
- ✅ 完整权重配置，完全自适应

#### 4.3.2 主窗口布局（v2.0）

```
┌─────────────────────────────────────────────────────────────┐
│ 菜单栏                                                       │
├─────────────────────────────────────────────────────────────┤
│ PanedWindow (垂直分割，权重 3:2:1)                            │
│ ├─ 权重: 3  上方区域（字段配置优先）                          │
│ │  ┌──────────────────┬──────────────────────────────┐      │
│ │  │ 协议选择区        │         字段配置区          │      │
│ │  │ (Treeview+搜索)  │         (可滚动+双列)       │      │
│ │  │  ▼ 链路层        │                              │      │
│ │  │    ○ Ethernet    │   字段1: [________]         │      │
│ │  │  ▼ 网络层        │   字段2: [________]         │      │
│ │  │    ○ IP          │   字段3: [________]         │      │
│ │  │    ○ VXLAN ⭐    │                              │      │
│ │  │                  │   [➕ 添加] [🔄 重置]        │      │
│ │  └──────────────────┴──────────────────────────────┘      │
│ │                                                            │
│ ├─ 权重: 2  预览区（左右分栏）                                │
│ │  ┌────────────────────────┬────────────────────────┐      │
│ │  │ 协议结构 (Treeview)     │   十六进制预览         │      │
│ │  │                        │   (Text+滚动条)        │      │
│ │  │ ▼ Ethernet            │   0000: 00 11 22...    │      │
│ │  │   [删] [↑] [↓]         │   0010: 33 44 55...    │      │
│ │  │   ▼ IP                │                        │      │
│ │  │     [删] [↑] [↓]       │                        │      │
│ │  └────────────────────────┴────────────────────────┘      │
│ │                                                            │
│ ├─ 权重: 1  命令区                                           │
│ │  [Scapy命令] [状态信息]                                    │
│ │  >>> Ether()/IP()/TCP()                                    │
│ │  [生成] [复制] [导出] [清空] [保存] [加载]                  │
├─────────────────────────────────────────────────────────────┤
│ 状态栏                                                       │
└─────────────────────────────────────────────────────────────┘
```

#### 4.3.3 协议选择区

**组件：** `ttk.Treeview` + `ttk.Entry` (搜索框)

**功能：**
- 树形结构显示协议分层（可展开/收起）
- 搜索框过滤协议
- 单选模式
- 图标标记隧道协议（⭐）

**数据结构：**
```python
self.protocols_by_layer = {
    "链路层": {
        "Ethernet": {"icon": "📡", "description": "以太网协议"},
    },
    "网络层": {
        "IP": {"icon": "🌐", "description": "IPv4协议"},
        "VXLAN": {"icon": "⭐", "description": "VXLAN隧道"},
    },
    "传输层": {
        "TCP": {"icon": "📦", "description": "TCP协议"},
        "UDP": {"icon": "📨", "description": "UDP协议"},
    },
    "隧道层": {
        "VXLAN": {"icon": "⭐", "description": "VXLAN隧道"},
    },
}
```

**交互：**
1. 点击分层节点：展开/收起
2. 点击协议节点：选中，触发字段配置更新
3. 搜索框输入：实时过滤显示的协议

#### 4.3.4 字段配置区

**组件：** `tk.Canvas` + `ttk.Scrollbar` + `ttk.Frame`

**布局策略：**
```python
def _layout_fields(self, fields: list):
    n = len(fields)
    
    if n <= 4:
        # 单列布局（4个及以下字段）
        for i, (label, key, default) in enumerate(fields):
            Label(row=i, column=0)
            Entry(row=i, column=1)
    else:
        # 双列布局（超过4个字段）
        mid = (n + 1) // 2
        # 左列
        for i in range(mid):
            Label(row=i, column=0)
            Entry(row=i, column=1)
        # 右列
        for i in range(n - mid):
            Label(row=i, column=2)
            Entry(row=i, column=3)
```

**按钮区：**
- `➕ 添加此协议`：将当前配置添加到报文
- `🔄 重置字段`：恢复所有字段默认值

**滚动支持：**
- Canvas + Scrollbar 实现垂直滚动
- 鼠标滚轮事件绑定

#### 4.3.5 报文预览区

**布局：** `ttk.PanedWindow` (水平分割，权重 1:1)

**左栏 - 协议结构：**
- 组件：`ttk.Treeview`
- 显示：树形协议层次
- 操作：每个节点带删除/上移/下移按钮（右键菜单）

**右栏 - 十六进制预览：**
- 组件：`tk.Text` + `ttk.Scrollbar` (垂直+水平)
- 显示：格式化十六进制数据
- 特性：等宽字体、自动换行禁用

#### 4.3.6 权重配置

**垂直方向（PanedWindow）：**
```python
# 主 PanedWindow (垂直)
self.main_paned = ttk.PanedWindow(orient="vertical")

# 添加三个区域，权重表示优先级
self.main_paned.add(top_frame, weight=3)      # 字段配置区 - 最高
self.main_paned.add(preview_frame, weight=2)  # 报文预览区 - 中等
self.main_paned.add(bottom_frame, weight=1)   # 命令区 - 最低

# 初始分割位置（像素）
# 上方: 300px, 中间: 500px, 底部: 剩余
```

**计算（窗口高度800px时）：**
- 上方：约 300px（37.5%）
- 中间：约 333px（41.6%）
- 底部：约 167px（20.8%）

**水平方向（上方区域）：**
```python
# 上方 PanedWindow (水平)
self.top_paned = ttk.PanedWindow(orient="horizontal")

# 两栏比例：1:3
self.top_paned.add(protocol_panel, weight=1)  # 协议选择区 (220px)
self.top_paned.add(field_panel, weight=3)     # 字段配置区 (660px)
```

**预览区（左右分栏）：**
```python
# 预览 PanedWindow (水平)
self.preview_paned = ttk.PanedWindow(orient="horizontal")

# 均分
self.preview_paned.add(structure_panel, weight=1)
self.preview_paned.add(hex_panel, weight=1)

# 初始位置：中间（各 50%）
```

#### 4.3.7 响应式行为

**窗口大小改变时：**

**垂直拉伸：**
- 额外空间优先分配给字段配置区（weight=3）
- 其次是报文预览区（weight=2）
- 命令区保持较小高度（weight=1）

**水平拉伸：**
- 上方区域：字段配置区获得更多空间（weight=3 vs 1）
- 预览区：左右均分（weight=1:1）

**最小尺寸：**
```python
self.root.minsize(1000, 600)
```

**内容溢出处理：**

| 区域 | 溢出处理 | 组件 |
|------|----------|------|
| 协议选择区 | 垂直滚动条 | Treeview + Scrollbar |
| 字段配置区 | 垂直滚动条 | Canvas + Scrollbar |
| 报文结构预览 | 垂直滚动条 | Treeview + Scrollbar |
| 十六进制预览 | 双滚动条 | Text + Scrollbar(水平+垂直) |

#### 4.3.8 空间利用率对比

| 区域 | v1.0占比 | v2.0占比 | 提升 |
|------|----------|----------|------|
| **字段配置区** | 33% | 50% | **+51%** |
| 报文预览区 | 40% | 35% | -12% |
| 命令区 | 20% | 15% | -25% |

### 4.4 大型报文处理优化

#### 4.4.1 分片处理策略
```python
class LargePacketHandler:
    """大型报文处理器"""
    
    CHUNK_SIZE = 1024 * 1024  # 1MB分片
    MEMORY_LIMIT = 100 * 1024 * 1024  # 100MB内存限制
    
    def __init__(self):
        self.chunks = []
    
    def process_large_packet(self, packet_data: bytes) -> List[bytes]:
        """分片处理大报文"""
        if len(packet_data) <= self.CHUNK_SIZE:
            return [packet_data]
        
        chunks = []
        for i in range(0, len(packet_data), self.CHUNK_SIZE):
            chunk = packet_data[i:i + self.CHUNK_SIZE]
            chunks.append(chunk)
        return chunks
    
    def should_use_streaming(self, packet_size: int) -> bool:
        """判断是否需要流式处理"""
        return packet_size > self.MEMORY_LIMIT
    
    def build_packet_streaming(self, protocols: List[BaseProtocol]) -> bytes:
        """流式构建报文"""
        # 使用生成器减少内存占用
        for protocol in reversed(protocols):
            yield protocol.encapsulate(b'')
```

#### 4.4.2 预览优化策略
```python
class PreviewOptimizer:
    """预览优化器"""
    
    MAX_PREVIEW_SIZE = 1024  # 预览最大1KB
    HEX_LINE_LIMIT = 16      # 十六进制每行16字节
    
    def generate_compact_preview(self, packet: bytes) -> str:
        """生成压缩的预览信息"""
        if len(packet) > self.MAX_PREVIEW_SIZE:
            preview_data = packet[:self.MAX_PREVIEW_SIZE]
            return f"报文长度: {len(packet)}字节 (已压缩预览前1KB)\n{self._format_hex(preview_data)}"
        return self._format_hex(packet)
    
    def _format_hex(self, data: bytes) -> str:
        """格式化十六进制显示"""
        lines = []
        for i in range(0, len(data), self.HEX_LINE_LIMIT):
            chunk = data[i:i + self.HEX_LINE_LIMIT]
            hex_part = ' '.join(f'{b:02X}' for b in chunk)
            lines.append(f"{i:04X}: {hex_part}")
        return '\n'.join(lines)
```

## 5. 测试策略

### 5.1 测试分层

#### 5.1.1 单元测试
```python
# tests/test_protocol/test_vxlan.py
class TestVXLANProtocol:
    """VXLAN协议单元测试"""
    
    def test_create_vxlan_with_valid_vni(self):
        """测试创建VXLAN协议"""
        vxlan = VXLANProtocol(vni=12345)
        assert vxlan.fields['vni'] == 12345
        assert vxlan.fields['dst_port'] == 4789
    
    def test_vxlan_invalid_vni(self):
        """测试无效的VNI值"""
        with pytest.raises(ValueError):
            VXLANProtocol(vni=10000000)  # 超过24位
    
    def test_vxlan_scapy_command(self):
        """测试Scapy命令生成"""
        vxlan = VXLANProtocol(vni=12345)
        command = vxlan.to_scapy_command()
        assert "VXLAN(vni=12345)" in command
    
    def test_vxlan_encapsulation(self):
        """测试VXLAN封装"""
        vxlan = VXLANProtocol(vni=12345)
        inner_data = b'Hello, World!'
        encapsulated = vxlan.encapsulate(inner_data)
        assert len(encapsulated) == len(inner_data) + 8  # VXLAN头部8字节
```

#### 5.1.2 集成测试
```python
# tests/test_integration/test_tunnel_integration.py
class TestTunnelIntegration:
    """隧道协议集成测试"""
    
    def test_vxlan_nested_structure(self):
        """测试VXLAN嵌套结构"""
        builder = PacketBuilder()
        builder.add_protocol(EthernetProtocol())
        builder.add_protocol(IPProtocol())
        builder.add_protocol(VXLANProtocol(vni=12345))
        builder.add_protocol(IPProtocol())
        builder.add_protocol(TCPProtocol())
        
        packet = builder.build_packet()
        assert packet is not None
        assert builder.tunnel_depth == 1
    
    def test_double_tunnel_depth_limit(self):
        """测试双层隧道深度限制"""
        builder = PacketBuilder()
        builder.add_protocol(VXLANProtocol(vni=100))
        builder.add_protocol(GREProtocol())
        
        assert builder.tunnel_depth == 2
        
        with pytest.raises(DepthLimitError):
            builder.add_protocol(IPinIPProtocol())
```

#### 5.1.3 性能测试
```python
# tests/test_performance/test_large_packet_performance.py
class TestLargePacketPerformance:
    """大型报文性能测试"""
    
    def test_large_packet_construction(self, benchmark):
        """测试大报文构造性能"""
        builder = PacketBuilder()
        builder.add_protocol(EthernetProtocol())
        builder.add_protocol(IPProtocol())
        builder.add_protocol(VXLANProtocol(vni=12345))
        
        large_payload = b'x' * (10 * 1024 * 1024)  # 10MB payload
        
        result = benchmark(builder.build_packet_with_payload, large_payload)
        assert result is not None
```

### 5.2 测试覆盖率要求
- **核心模块**: ≥ 90%
- **协议模块**: ≥ 85%
- **GUI模块**: ≥ 70%
- **工具模块**: ≥ 80%

### 5.3 测试工具配置
```ini
# pytest.ini
[tool:pytest]
testpaths = src/tests
addopts = --cov=src --cov-report=html --cov-report=term-missing
filterwarnings = ignore::DeprecationWarning
```

## 6. 开发计划时间表

### 6.1 项目阶段划分

#### 第一阶段：基础设施搭建（第1-2周）
**目标**: 建立开发环境、项目结构和基础工具链

**第1周**: 环境搭建
- [ ] 创建项目目录结构
- [ ] 初始化Git仓库
- [ ] 配置虚拟环境
- [ ] 安装基础依赖（scapy, pytest, black, flake8等）
- [ ] 配置静态检查工具
- [ ] 编写Makefile
- [ ] 配置CI/CD（GitHub Actions）

**第2周**: 测试框架搭建
- [ ] 配置pytest
- [ ] 编写测试基类和辅助工具
- [ ] 配置Git hooks（pre-commit, pre-push）
- [ ] 编写开发文档
- [ ] 建立代码规范文档
- [ ] 初始化README.md

**里程碑1**: 项目基础设施就绪，能够通过静态检查

#### 第二阶段：核心功能开发（第3-5周）
**目标**: 实现报文构造核心类和基础协议

**第3周**: 核心类开发
- [ ] 编写PacketBuilder测试（TDD）
- [ ] 实现PacketBuilder类
- [ ] 编写Protocol基类测试
- [ ] 实现Protocol基类
- [ ] 编写TunnelManager测试
- [ ] 实现TunnelManager类
- [ ] 集成测试和代码重构

**第4周**: 基础协议实现
- [ ] 编写Ethernet协议测试
- [ ] 实现Ethernet协议
- [ ] 编写IP协议测试
- [ ] 实现IP协议
- [ ] 编写TCP/UDP协议测试
- [ ] 实现TCP/UDP协议
- [ ] 协议集成测试

**第5周**: Scapy集成
- [ ] 编写ScapyWrapper测试
- [ ] 实现ScapyWrapper类
- [ ] 生成Scapy命令功能
- [ ] 报文构建和解析
- [ ] 端到端测试

**里程碑2**: 核心功能完成，能够通过所有单元测试

#### 第三阶段：隧道协议开发（第6-8周）
**目标**: 实现VXLAN、GRE、IP-in-IP隧道协议

**第6周**: VXLAN协议（最高优先级）
- [ ] 编写VXLAN协议完整测试套件
- [ ] 实现VXLANProtocol类
- [ ] VNI验证和配置
- [ ] UDP端口配置
- [ ] VXLAN封装逻辑
- [ ] Scapy命令生成
- [ ] 单元测试和集成测试

**第7周**: GRE协议
- [ ] 编写GRE协议测试
- [ ] 实现GREProtocol类
- [ ] 协议类型配置
- [ ] GRE封装逻辑
- [ ] 单元测试和集成测试

**第8周**: IP-in-IP协议和嵌套控制
- [ ] 编写IP-in-IP协议测试
- [ ] 实现IPinIPProtocol类
- [ ] 嵌套深度控制测试
- [ ] 实现深度限制逻辑
- [ ] 多层隧道集成测试
- [ ] 性能测试

**里程碑3**: 所有隧道协议完成，2层嵌套深度限制生效

#### 第四阶段：GUI开发（第9-11周）✅ 已完成（v2.0重构）
**目标**: 实现Tkinter界面，支持所有功能

**状态**: GUI界面已完全重构为v2.0版本，采用PanedWindow布局

**第9周**: 基础界面（已完成）
- [x] 搭建Tkinter主窗口框架（使用PanedWindow）
- [x] 实现垂直三分布局（权重3:2:1）
- [x] 重构协议选择区（Treeview树形+搜索框）
- [x] 重构字段配置区（Canvas滚动+双列布局）
- [x] 移除独立操作控制区，集成到底部

**第10周**: 预览和操作区（已完成）
- [x] 报文预览区左右分栏（PanedWindow水平分割）
- [x] 左栏：协议结构Treeview（带右键菜单）
- [x] 右栏：十六进制预览（双滚动条）
- [x] Scapy命令区（标签页）
- [x] 状态信息区（标签页）
- [x] 报文操作按钮（水平排列）
- [x] 复制和导出功能

**第11周**: 界面优化（已完成）
- [x] 实现可拖拽分隔条（PanedWindow）
- [x] 字段配置区支持单/双列自适应
- [x] 所有区域添加滚动条支持
- [x] 添加"重置字段"功能按钮
- [x] 界面集成测试

**重构改进（v2.0）**:
- 字段配置区空间增加51%（50% vs 33%）
- 统一使用PanedWindow布局，完全响应式
- 报文预览改为左右对照，信息密度提升
- 移除独立操作区，界面更简洁

**里程碑4**: ✅ GUI v2.0界面完整，所有功能可用

#### 第五阶段：高级功能与优化（第12-13周）
**目标**: 大型报文处理和性能优化

**第12周**: 大型报文处理
- [ ] 编写LargePacketHandler测试
- [ ] 实现分片处理逻辑
- [ ] 实现流式处理逻辑
- [ ] 预览优化策略
- [ ] 内存管理优化
- [ ] 性能测试

**第13周**: 性能优化和代码重构
- [ ] 代码性能分析
- [ ] 算法优化
- [ ] 界面响应优化
- [ ] 重构和代码清理
- [ ] 完整回归测试

**里程碑5**: 性能优化完成，支持大型报文处理

#### 第六阶段：测试完善与文档（第14周）
**目标**: 完善测试覆盖率和编写文档

**第14周**: 测试和文档
- [ ] 补充缺失的测试用例
- [ ] 达到覆盖率目标（≥90%）
- [ ] 编写用户手册
- [ ] 编写API文档
- [ ] 编写部署文档
- [ ] 更新README.md
- [ ] 代码审查和修复

**里程碑6**: 测试覆盖率达标，文档完整

#### 第七阶段：交付与发布（第15周）
**目标**: 项目交付和版本发布

**第15周**: 交付准备
- [ ] 最终代码审查
- [ ] 性能基准测试
- [ ] 安全漏洞扫描
- [ ] 打包和发布
- [ ] 编写发布说明
- [ ] 创建GitHub Release
- [ ] 项目总结

**最终里程碑**: 项目成功交付，版本发布

### 6.2 时间安排表

| 周次 | 阶段 | 主要任务 | 里程碑 | 状态 |
|------|------|----------|--------|------|
| 1-2 | 基础设施 | 环境搭建、工具链配置 | 基础设施就绪 | ✅ 已完成 |
| 3-5 | 核心功能 | PacketBuilder、基础协议、Scapy集成 | 核心功能完成 | ✅ 已完成 |
| 6-8 | 隧道协议 | VXLAN、GRE、IP-in-IP、嵌套控制 | 隧道协议部分完成 | ⚠️ 部分完成 |
| 9-11 | GUI开发 | Tkinter界面v2.0重构（PanedWindow布局） | GUI v2.0完成 | ✅ 已完成 |
| 12-13 | 高级功能 | 大型报文处理、性能优化 | 性能达标 | 📝 待实施 |
| 14 | 测试与文档 | 补充测试、编写文档 | 文档完整 | 📝 待实施 |
| 15 | 交付发布 | 最终审查、打包发布 | 项目交付 | 📝 待实施 |

**说明**:
- ✅ **已完成**: 已实现并通过测试
- ⚠️ **部分完成**: 部分功能已实现，剩余功能待开发
- 📝 **待实施**: 尚未开始实施

### 6.3 资源分配

#### 6.3.1 人力资源
- **项目负责人**: 1人（架构设计、代码审查）
- **核心开发**: 1-2人（核心功能、协议实现）
- **测试工程师**: 1人（测试用例编写、覆盖率保障）
- **文档工程师**: 1人（用户手册、API文档）

#### 6.3.2 开发工具
- **IDE**: PyCharm / VSCode
- **版本控制**: Git + GitHub
- **CI/CD**: GitHub Actions
- **测试**: pytest + coverage
- **代码质量**: black + flake8 + mypy + bandit

## 7. 质量保证

### 7.1 代码质量标准
- **PEP8规范**: 100%遵循
- **类型注解**: 所有函数必须有类型注解
- **文档字符串**: 所有类和方法必须有docstring
- **圈复杂度**: 不超过10
- **函数行数**: 不超过50行
- **模块行数**: 不超过500行

### 7.2 测试质量标准
- **测试覆盖率**: 核心模块≥90%，整体≥80%
- **测试独立性**: 每个测试用例独立运行
- **测试可重复性**: 相同的输入总是产生相同的输出
- **测试速度**: 单元测试<1秒，集成测试<10秒

### 7.3 代码审查流程
1. **自我审查**: 开发者自己审查代码
2. **静态检查**: 自动化工具检查
3. **同行审查**: 团队成员相互审查
4. **合并审查**: PR合并前的最终审查

### 7.4 持续集成检查清单
- [ ] 代码格式化检查通过（black + isort）
- [ ] 语法和风格检查通过（flake8）
- [ ] 类型检查通过（mypy）
- [ ] 安全检查通过（bandit）
- [ ] 单元测试通过（pytest）
- [ ] 集成测试通过（pytest）
- [ ] 测试覆盖率达标（≥90%）
- [ ] 性能测试通过（benchmark）

## 8. 风险管理

### 8.1 风险识别与缓解

| 风险 | 概率 | 影响 | 缓解措施 | 责任人 |
|------|------|------|----------|--------|
| Tkinter性能限制 | 中 | 中 | 异步处理、分片加载、预览优化 | 开发团队 |
| 大型报文内存溢出 | 高 | 高 | 流式处理、分片策略、内存监控 | 架构师 |
| 协议兼容性问题 | 中 | 中 | 完整测试覆盖、协议验证、集成测试 | 测试团队 |
| 开发进度延迟 | 中 | 中 | 优先级管理、迭代开发、里程碑监控 | 项目经理 |
| Scapy版本兼容性 | 低 | 中 | 版本锁定、兼容性测试、文档说明 | 开发团队 |
| 第三方依赖安全漏洞 | 低 | 高 | 定期安全扫描、及时更新、漏洞监控 | 安全团队 |

### 8.2 应急预案
- **进度延迟**: 增加资源、调整范围、延长工期
- **技术难题**: 寻求社区帮助、使用替代方案、外包解决
- **人员变动**: 知识共享、文档完善、交叉培训
- **工具故障**: 备用工具、本地缓存、手动执行

## 9. 交付物清单

### 9.1 源代码
- [ ] 完整的Python源代码
- [ ] 配置文件（pyproject.toml, requirements.txt等）
- [ ] 构建脚本（Makefile）
- [ ] Git仓库（包含完整提交历史）

### 9.2 测试相关
- [ ] 测试用例集（≥90%覆盖率）
- [ ] 测试报告
- [ ] 性能基准测试报告
- [ ] 代码覆盖率报告

### 9.3 文档
- [ ] 项目README.md
- [ ] 用户手册（USER_GUIDE.md）
- [ ] API文档（API_REFERENCE.md）
- [ ] 开发文档（DEVELOPMENT.md）
- [ ] 部署文档（DEPLOYMENT.md）
- [ ] 变更日志（CHANGELOG.md）

### 9.4 发布包
- [ ] 源代码分发包（sdist）
- [ ] 二进制分发包（wheel）
- [ ] Docker镜像（可选）
- [ ] GitHub Release

## 10. 验收标准

### 10.1 功能验收

#### 核心功能
- [x] 支持Ethernet、IP、TCP、UDP协议
- [x] 支持VXLAN隧道协议（最高优先级）
- [ ] 支持GRE和IP-in-IP隧道协议
- [ ] 实现2层嵌套深度限制
- [x] 生成正确的Scapy构造命令
- [x] 实现报文预览、复制、导出功能
- [ ] 大型报文（>100MB）处理正常

#### GUI v2.0 功能验收（已重构）
- [x] 采用PanedWindow可拖拽分隔布局
- [x] 垂直三分权重配置（3:2:1）
- [x] 协议选择区：Treeview树形+搜索框
- [x] 字段配置区：Canvas滚动+智能双列布局
- [x] 报文预览区：左右分栏对照显示
- [x] 所有区域添加滚动条支持
- [x] 实现"重置字段"功能
- [x] 协议结构Treeview带右键菜单操作
- [x] 完全响应式，自适应窗口大小变化
- [x] 最小尺寸限制1000x600生效

#### 待实现功能
- [ ] GRE和IP-in-IP隧道协议支持
- [ ] 2层嵌套深度限制
- [ ] 大型报文（>100MB）优化处理

### 10.2 质量验收
- [ ] 测试覆盖率≥90%
- [ ] 静态检查零错误
- [ ] 零高危安全漏洞
- [ ] 代码符合PEP8规范
- [ ] 所有函数有类型注解
- [ ] 所有类和方法有文档字符串

### 10.3 性能验收

#### 核心性能
- [ ] 报文构造时间<1秒（1MB报文）
- [x] 界面响应时间<100ms
- [ ] 内存使用<200MB（100MB报文）
- [ ] 支持并发操作

#### GUI v2.0 性能验收
- [x] 窗口大小改变时布局自适应流畅
- [x] PanedWindow分隔条拖拽无卡顿
- [x] 字段配置区滚动流畅（Canvas+Scrollbar）
- [x] 报文预览区双栏同步更新正常
- [x] 快速添加10+协议界面响应正常
- [x] 最大化/最小化窗口无闪烁

### 10.4 文档验收
- [ ] 用户手册完整
- [ ] API文档完整
- [ ] 部署文档清晰
- [ ] 代码注释充分

## 11. 项目监控

### 11.1 进度监控
- **每日站会**: 15分钟，同步进度和问题
- **每周复盘**: 1小时，回顾本周工作和计划下周
- **里程碑评审**: 每个里程碑结束时进行评审

### 11.2 质量监控
- **代码审查**: 每次PR必须经过审查
- **测试监控**: 每日检查测试覆盖率和失败用例
- **性能监控**: 每周运行性能基准测试

### 11.3 风险监控
- **风险登记册**: 维护风险列表，定期更新
- **风险预警**: 风险概率或影响变化时及时预警
- **风险应对**: 制定风险应对计划并执行

## 12. 项目总结

### 12.1 关键成功因素
1. **严格遵循TDD流程**: 先测试后实现，确保代码质量
2. **静态检查优先**: 代码提交前必须通过所有静态检查
3. **优先级管理**: VXLAN优先，其他协议次之
4. **持续集成**: 自动化测试和代码检查
5. **团队协作**: 有效沟通和知识共享

### 12.2 GUI v2.0 重构总结

**重构背景:**
原GUI v1.0采用三栏布局（协议选择、字段配置、操作控制），存在空间利用率低、pack/grid混用、自适应能力差等问题。

**重构内容:**
1. **布局架构升级**: 从三栏改为两栏+PanedWindow，支持可拖拽分隔
2. **协议选择优化**: 从双层下拉菜单改为Treeview树形+搜索框
3. **字段配置增强**: 添加Canvas滚动+智能双列布局（字段≤4单列，>4双列）
4. **预览区重设计**: 从上下堆叠改为左右分栏对照显示
5. **操作区整合**: 移除独立操作控制区，按钮集成到底部

**重构收益:**
- 字段配置区空间增加51%（50% vs 33%）
- 完全响应式，自适应窗口大小
- 代码结构更清晰，100%统一布局管理器
- 用户体验显著提升，操作流更顺畅

**技术亮点:**
- 使用PanedWindow实现可拖拽分隔条
- Canvas+Scrollbar实现字段配置区滚动
- 权重配置（3:2:1）确保优先级合理分配
- 所有区域带滚动条，支持溢出处理

### 12.3 当前状态

**已完成:**
- ✅ 项目基础设施搭建
- ✅ 核心报文构造功能（PacketBuilder）
- ✅ 基础协议（Ethernet、IP、TCP、UDP）
- ✅ VXLAN隧道协议（最高优先级）
- ✅ GUI v2.0重构（PanedWindow布局）

**待完成:**
- ⏳ GRE和IP-in-IP隧道协议
- ⏳ 2层嵌套深度限制
- ⏳ 大型报文（>100MB）优化
- ⏳ 完整文档编写

### 12.4 预期成果
- 功能完整的GUI报文构造工具
- 高质量的代码库（覆盖率≥90%）
- 完善的文档和测试用例
- 可持续维护的架构设计
- 活跃的社区贡献（可选）

---

**制定日期**: 2026-02-11  
**更新日期**: 2026-02-13（GUI v2.0重构完成）  
**版本**: 2.0.0  
**作者**: PktGen开发团队
