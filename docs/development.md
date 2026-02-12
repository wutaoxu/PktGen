# PktGen 开发计划

## 项目概述

PktGen是一个Python GUI项目，用于构造网络报文。项目采用Tkinter作为GUI框架，通过逐层添加报文头和payload的方式构造报文，并生成Scapy对应的构造命令，提供报文预览、复制等功能。

## 开发计划简要版本

### 1. 项目初始化
- 建立项目目录结构
- 设置Python虚拟环境
- 安装基础依赖

### 2. 核心功能开发
- 实现报文构造核心类
- 集成Scapy支持
- 创建协议模块（Ethernet/IP/TCP/UDP/HTTP）

### 3. 隧道协议支持
- 支持VXLAN隧道协议（最高优先级）
- 支持GRE和IP-in-IP隧道协议
- 实现2层嵌套深度控制

### 4. GUI界面开发
- 创建Tkinter应用框架
- 实现隧道配置界面
- 添加报文预览功能

### 5. 质量保证
- 建立TDD测试框架
- 配置静态检查工具
- 设置Git工作流

### 6. 性能优化
- 处理大型报文的优化策略
- 异步处理机制
- 内存管理优化

## 开发计划详细版本

### 第一阶段：项目基础架构

#### 1.1 项目结构建立
```
PktGen/
├── src/                    # 源代码目录
│   ├── __init__.py
│   ├── main.py            # 主应用入口
│   ├── gui/               # GUI界面
│   │   ├── __init__.py
│   │   ├── main_window.py
│   │   ├── packet_builder.py
│   │   └── preview_panel.py
│   ├── core/               # 核心业务逻辑
│   │   ├── __init__.py
│   │   ├── packet.py      # 报文核心类
│   │   ├── scapy_wrapper.py
│   │   └── protocol/      # 协议模块
│   │       ├── __init__.py
│   │       ├── base_protocol.py
│   │       ├── ethernet.py
│   │       ├── ip.py
│   │       ├── tcp.py
│   │       ├── udp.py
│   │       ├── vxlan.py
│   │       ├── gre.py
│   │       └── ip_in_ip.py
│   └── utils/              # 工具类
│       ├── __init__.py
│       ├── clipboard.py
│       ├── logger.py
│       └── large_packet_handler.py
├── tests/                  # 测试目录
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_packet.py
│   ├── test_scapy_wrapper.py
│   ├── test_protocol/
│   │   ├── __init__.py
│   │   ├── test_base_protocol.py
│   │   ├── test_vxlan.py
│   │   ├── test_gre.py
│   │   └── test_ip_in_ip.py
│   ├── test_gui/
│   │   ├── __init__.py
│   │   ├── test_main_window.py
│   │   └── test_packet_builder.py
│   └── test_utils/
│       ├── __init__.py
│       └── test_large_packet_handler.py
├── docs/                   # 文档目录
│   ├── README.md
│   ├── usage.md
│   ├── api_reference.md
│   └── development.md
├── requirements.txt        # 依赖文件
├── pyproject.toml         # 项目配置
├── README.md              # 项目说明
└── .gitignore             # Git忽略文件
```

#### 1.2 虚拟环境设置
```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 安装基础依赖
pip install -r requirements.txt

# 安装开发依赖
pip install -r requirements-dev.txt
```

### 第二阶段：核心功能开发

#### 2.1 报文核心类实现
```python
# src/core/packet.py
class Packet:
    def __init__(self):
        self.protocols = []
        self.tunnel_depth = 0
    
    def add_protocol(self, protocol: IPacketProtocol):
        # 添加协议到报文结构
        pass
    
    def remove_protocol(self, protocol_name: str):
        # 删除协议
        pass
    
    def build_packet(self) -> bytes:
        # 构建最终报文
        pass
```

#### 2.2 Scapy集成
```python
# src/core/scapy_wrapper.py
class ScapyWrapper:
    @staticmethod
    def generate_scapy_command(packet: Packet) -> str:
        # 生成Scapy构造命令
        pass
    
    @staticmethod
    def parse_scapy_command(command: str) -> Packet:
        # 解析Scapy命令
        pass
```

#### 2.3 基础协议实现
```python
# src/core/protocol/ethernet.py
class Ethernet(BaseProtocol):
    def __init__(self, src_mac: str, dst_mac: str):
        self.src_mac = src_mac
        self.dst_mac = dst_mac
    
    def to_scapy_command(self) -> str:
        return f"Ether(src='{self.src_mac}', dst='{self.dst_mac}')"
```

### 第三阶段：隧道协议支持

#### 3.1 VXLAN协议实现（最高优先级）
```python
# src/core/protocol/vxlan.py
class VXLAN(BaseTunnelProtocol):
    def __init__(self, vni: int, inner_protocol: Optional[IPacketProtocol] = None):
        self.vni = vni
        self.inner_protocol = inner_protocol
    
    def encapsulate_packet(self, inner_packet: bytes) -> bytes:
        # VXLAN封装逻辑
        pass
    
    def to_scapy_command(self) -> str:
        return f"VXLAN(vni={self.vni})"
```

#### 3.2 GRE协议实现
```python
# src/core/protocol/gre.py
class GRE(BaseTunnelProtocol):
    def __init__(self, protocol_type: str, inner_protocol: Optional[IPacketProtocol] = None):
        self.protocol_type = protocol_type
        self.inner_protocol = inner_protocol
    
    def encapsulate_packet(self, inner_packet: bytes) -> bytes:
        # GRE封装逻辑
        pass
```

#### 3.3 IP-in-IP协议实现
```python
# src/core/protocol/ip_in_ip.py
class IPinIP(BaseTunnelProtocol):
    def __init__(self, protocol_number: int, inner_protocol: Optional[IPacketProtocol] = None):
        self.protocol_number = protocol_number
        self.inner_protocol = inner_protocol
    
    def encapsulate_packet(self, inner_packet: bytes) -> bytes:
        # IP-in-IP封装逻辑
        pass
```

#### 3.4 嵌套深度控制
```python
# src/core/tunnel_depth_validator.py
class TunnelDepthValidator:
    MAX_DEPTH = 2
    
    def validate_depth(self, protocols: List[IPacketProtocol]) -> bool:
        tunnel_count = sum(1 for p in protocols if isinstance(p, TunnelProtocol))
        return tunnel_count <= self.MAX_DEPTH
    
    def get_current_depth(self, protocols: List[IPacketProtocol]) -> int:
        return sum(1 for p in protocols if isinstance(p, TunnelProtocol)
```

### 第四阶段：GUI界面开发

#### 4.1 Tkinter应用框架
```python
# src/gui/main_window.py
class MainWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.create_widgets()
        self.setup_layout()
    
    def create_widgets(self):
        # 创建所有界面组件
        self.create_menu()
        self.create_protocol_selector()
        self.create_field_config_area()
        self.create_preview_area()
        self.create_scapy_command_area()
        self.create_status_area()
    
    def setup_layout(self):
        # 设置界面布局
        pass
```

#### 4.2 隧道配置界面
```python
# src/gui/packet_builder.py
class PacketBuilderGUI:
    def __init__(self, parent):
        self.parent = parent
        self.create_tunnel_config_area()
        self.create_protocol_config_area()
    
    def create_tunnel_config_area(self):
        # 创建隧道配置界面
        self.tunnel_type_var = tk.StringVar()
        self.tunnel_type_combo = ttk.Combobox(
            self.parent, textvariable=self.tunnel_type_var
        )
        self.tunnel_type_combo['values'] = ['VXLAN', 'GRE', 'IP-in-IP']
        self.tunnel_type_combo.current(0)
        self.tunnel_type_combo.pack()
        
        # 根据隧道类型显示相应参数
        self.create_vxlan_params()
        self.create_gre_params()
        self.create_ipinip_params()
    
    def create_vxlan_params(self):
        # VXLAN参数配置
        self.vni_var = tk.IntVar()
        self.vni_entry = tk.Entry(self.parent, textvariable=self.vni_var)
        self.vni_entry.pack()
```

#### 4.3 报文预览功能
```python
# src/gui/preview_panel.py
class PreviewPanel:
    def __init__(self, parent):
        self.parent = parent
        self.create_structure_tree()
        self.create_hex_viewer()
        self.create_packet_info()
    
    def create_structure_tree(self):
        # 创建报文结构树
        self.tree = ttk.Treeview(self.parent)
        self.tree.pack(fill='both', expand=True)
    
    def update_preview(self, packet: Packet):
        # 更新报文预览
        self.tree.delete(*self.tree.get_children())
        self._update_tree(packet.protocols)
    
    def _update_tree(self, protocols: List[IPacketProtocol], parent_id=""):
        for protocol in protocols:
            item_id = self.tree.insert(parent_id, 'end', text=protocol.name)
            if isinstance(protocol, TunnelProtocol):
                self._update_tree(protocol.inner_protocols, item_id)
```

### 第五阶段：质量保证

#### 5.1 TDD测试框架
```python
# tests/conftest.py
import pytest
from src.core.packet import Packet
from src.core.protocol.ethernet import Ethernet

@pytest.fixture
def sample_packet():
    packet = Packet()
    packet.add_protocol(Ethernet("00:00:00:00:00:01", "00:00:00:00:00:02"))
    return packet

@pytest.fixture
def vxlan_protocol():
    return VXLAN(vni=12345)
```

#### 5.2 静态检查配置
```ini
# setup.cfg
[flake8]
max-line-length = 88
extend-ignore = E203, E266, E501, W503

[isort]
multi_line_output=3
include_trailing_comma=True
force_grid_wrap=0
use_parentheses=True
ensure_newline_before_comments=True
line_length=88

[mypy]
python_version = 3.9
warn_return_any = True
warn_unused_configs = True
disallow_untyped_defs = True
disallow_incomplete_defs = True
check_untyped_defs = True
disallow_untyped_decorators = True
no_implicit_optional = True
warn_redundant_casts = True
warn_unused_ignores = True
warn_no_return = True
warn_unreachable = True
strict_equality = True

[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = --cov=src --cov-report=html --cov-report=term-missing
```

### 第六阶段：性能优化

#### 6.1 大型报文处理
```python
# src/utils/large_packet_handler.py
class LargePacketHandler:
    def __init__(self):
        self.chunk_size = 1024 * 1024  # 1MB分片大小
        self.memory_limit = 100 * 1024 * 1024  # 100MB内存限制
    
    def process_large_packet(self, packet_data: bytes) -> List[bytes]:
        """将大报文分片处理"""
        chunks = []
        for i in range(0, len(packet_data), self.chunk_size):
            chunks.append(packet_data[i:i + self.chunk_size])
        return chunks
    
    def should_use_streaming(self, packet_size: int) -> bool:
        """判断是否需要使用流式处理"""
        return packet_size > self.memory_limit
    
    def generate_compact_preview(self, packet: bytes) -> str:
        """生成压缩的预览信息"""
        if len(packet) > 1024:  # 超过1KB压缩预览
            preview = packet[:1024]
            return f"报文长度: {len(packet)}字节 (已压缩预览)\n{preview}"
        return packet
```

#### 6.2 异步处理
```python
# src/gui/async_worker.py
class AsyncWorker:
    def __init__(self):
        self.thread = None
        self.result = None
    
    def run_in_background(self, func, *args, **kwargs):
        """在后台线程运行函数"""
        self.thread = threading.Thread(target=self._run, args=(func, args, kwargs))
        self.thread.start()
    
    def _run(self, func, args, kwargs):
        try:
            self.result = func(*args, **kwargs)
        except Exception as e:
            self.result = e
    
    def is_finished(self) -> bool:
        """检查是否完成"""
        return not self.thread or not self.thread.is_alive()
    
    def get_result(self):
        """获取结果"""
        if isinstance(self.result, Exception):
            raise self.result
        return self.result
```

## 实施顺序

1. **第一周：项目初始化**
   - 建立项目结构
   - 设置虚拟环境
   - 配置开发工具

2. **第二周：核心功能开发**
   - 实现报文核心类
   - 集成Scapy支持
   - 创建基础协议

3. **第三周：隧道协议支持**
   - 实现VXLAN协议
   - 实现GRE协议
   - 实现IP-in-IP协议
   - 实现嵌套深度控制

4. **第四周：GUI界面开发**
   - 创建Tkinter框架
   - 实现隧道配置界面
   - 添加报文预览功能

5. **第五周：质量保证**
   - 建立TDD测试框架
   - 编写测试用例
   - 配置静态检查

6. **第六周：性能优化**
   - 实现大型报文处理
   - 添加异步处理
   - 优化内存使用

7. **第七周：集成测试**
   - 端到端测试
   - 性能测试
   - 用户验收测试

8. **第八周：发布准备**
   - 编写文档
   - 配置CI/CD
   - 发布版本

## 技术栈

- **编程语言**：Python 3.9+
- **GUI框架**：Tkinter
- **网络库**：Scapy
- **测试框架**：pytest
- **代码质量**：flake8, black, isort, mypy, bandit
- **版本控制**：Git
- **CI/CD**：GitHub Actions
- **虚拟环境**：venv

## 开发规范

### 代码规范
- 遵循PEP8规范
- 使用black进行代码格式化
- 使用isort进行导入排序
- 使用mypy进行类型检查

### 提交规范
- 使用Angular提交规范
- 每次提交都必须通过测试
- 提交信息要描述清楚变更内容

### 测试规范
- 所有功能必须有对应的测试
- 边界情况必须测试
- 性能关键代码要测试
- 测试覆盖率不低于90%

## 项目进度跟踪

使用Git分支进行功能开发，每个功能都在独立的分支上开发，开发完成后合并到develop分支，经过测试后合并到main分支发布。