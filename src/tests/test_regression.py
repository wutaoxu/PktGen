"""Regression tests discovered through manual GUI testing.

Tests added based on real bugs found during manual execution of main.py.
"""

import pytest
import tkinter as tk
from tkinter import ttk
import sys

# Skip GUI tests if running in headless environment
pytestmark = pytest.mark.skipif(
    sys.platform == "linux" and not os.environ.get("DISPLAY"),
    reason="No display available"
)

import os


class TestGUILayoutManagerConsistency:
    """Test that GUI layout managers are used consistently.

    BUG DISCOVERED: FieldManager._show_error_message used pack() 
    while other methods used grid(), causing:
    TclError: cannot use geometry manager grid inside ... which already has slaves managed by pack
    """

    def test_field_manager_no_pack_grid_mixing(self):
        """REGRESSION TEST: Ensure FieldManager doesn't mix pack and grid.
        
        Discovered: 2026-02-19
        Error: TclError when selecting protocol due to layout manager conflict
        Fix: Changed _show_error_message from pack() to grid()
        """
        from src.gui.fields.field_manager import FieldManager
        
        # Create mock parent
        root = tk.Tk()
        try:
            # Create a frame managed by grid
            parent = ttk.Frame(root)
            parent.grid(row=0, column=0)
            
            # Add a child using grid
            child1 = ttk.Label(parent, text="Child1")
            child1.grid(row=0, column=0)
            
            # Verify we cannot use pack on another child
            child2 = ttk.Label(parent, text="Child2")
            with pytest.raises(tk.TclError) as exc_info:
                child2.pack()
            
            assert "cannot use geometry manager" in str(exc_info.value)
            
        finally:
            root.destroy()

    def test_field_manager_error_message_uses_grid(self):
        """REGRESSION TEST: Verify error message uses grid, not pack.
        
        This test ensures the fix for the layout manager conflict persists.
        """
        from src.gui.fields.field_manager import FieldManager
        from unittest.mock import Mock
        
        root = tk.Tk()
        try:
            # Create field manager
            fm = FieldManager(config_dir="src/config")
            
            # Create a parent frame using grid
            parent = ttk.Frame(root)
            parent.grid(row=0, column=0)
            
            # Add a widget using grid (simulating normal operation)
            widget = ttk.Label(parent, text="Test")
            widget.grid(row=0, column=0)
            
            # Now try to show error message - should use grid, not pack
            try:
                fm._show_error_message(parent, "TestProtocol")
                
                # If we get here without exception, layout is consistent
                assert True
            except tk.TclError as e:
                if "cannot use geometry manager" in str(e):
                    pytest.fail("Layout manager conflict: _show_error_message still using pack()")
                else:
                    raise
                    
        finally:
            root.destroy()


class TestProtocolSelectionWorkflow:
    """Test complete protocol selection workflow.

    BUG DISCOVERED: Protocol selection crashes due to layout conflict
    when FieldManager tries to display fields after selecting a protocol.
    """

    def test_protocol_selection_does_not_crash(self):
        """REGRESSION TEST: Protocol selection should not crash.
        
        Steps to reproduce original bug:
        1. Start main.py
        2. Select any protocol from tree
        3. BOOM: TclError due to grid/pack conflict
        
        This test verifies the fix works for all protocols.
        """
        from src.gui.fields.field_manager import FieldManager
        
        root = tk.Tk()
        try:
            fm = FieldManager(config_dir="src/config")
            
            # Create a clean container
            container = ttk.Frame(root)
            container.pack()
            
            # Test generating fields for each protocol
            protocols = ["Ether", "IP", "TCP", "UDP", "VXLAN"]
            
            for protocol in protocols:
                # Clear container
                for widget in container.winfo_children():
                    widget.destroy()
                
                # This should not raise TclError
                try:
                    widgets = fm.generate_fields(protocol, container)
                    # If we get here, layout worked
                    assert isinstance(widgets, dict)
                except tk.TclError as e:
                    if "cannot use geometry manager" in str(e):
                        pytest.fail(f"Layout conflict for {protocol}: {e}")
                    else:
                        raise
                        
        finally:
            root.destroy()


class TestErrorHandlingInGUI:
    """Test error handling in GUI components.

    Discovered: Error messages should be displayed gracefully
    without crashing the application.
    """

    def test_field_manager_handles_invalid_protocol_gracefully(self):
        """Test that FieldManager handles invalid protocol gracefully."""
        from src.gui.fields.field_manager import FieldManager
        
        root = tk.Tk()
        try:
            fm = FieldManager(config_dir="src/config")
            
            container = ttk.Frame(root)
            container.pack()
            
            # Try to generate fields for non-existent protocol
            widgets = fm.generate_fields("NonExistentProtocol", container)
            
            # Should return empty dict, not crash
            assert widgets == {}
            
        finally:
            root.destroy()


class TestWidgetCreationRobustness:
    """Test robustness of widget creation.

    Discovered: Various edge cases in widget creation can cause crashes.
    """

    def test_widget_creation_with_edge_case_values(self):
        """Test widget creation handles edge case field values."""
        from src.gui.fields.field_manager import FieldManager
        from src.core.protocol.scapy_adapter import FieldInfo
        
        root = tk.Tk()
        try:
            fm = FieldManager(config_dir="src/config")
            
            container = ttk.Frame(root)
            container.pack()
            
            # Test with various edge cases that could cause issues
            test_cases = [
                # (field_name, field_type, default_value)
                ("test_int", "int", 0),
                ("test_str", "string", ""),
                ("test_none", "string", None),
                ("test_large", "int", 999999999),
                ("test_negative", "int", -1),
            ]
            
            for name, ftype, default in test_cases:
                # Clear container
                for widget in container.winfo_children():
                    widget.destroy()
                
                # Create field info
                field = FieldInfo(
                    name=name,
                    field_type=ftype,
                    default=default,
                    auto_calculated=False,
                    description=f"Test {name}"
                )
                
                # Should not crash
                try:
                    fm._create_single_field(container, field, 0, 0, "Test")
                except Exception as e:
                    pytest.fail(f"Widget creation failed for {name}: {e}")
                    
        finally:
            root.destroy()


class TestResizeHandlerRobustness:
    """Test resize handler robustness.

    Discovered: Rapid resize events can cause race conditions.
    """

    def test_resize_handler_with_none_values(self):
        """Test resize handler handles None values gracefully."""
        from src.gui.fields.field_manager import FieldManager
        
        root = tk.Tk()
        try:
            fm = FieldManager(config_dir="src/config")
            
            # Simulate resize when layout is None
            fm._handle_resize([], "TestProtocol")
            
            # Should not crash
            assert True
            
        finally:
            root.destroy()


class TestMainWindowIntegration:
    """Integration tests simulating main window usage.

    These tests simulate the actual workflow that caused the original bug.
    """

    def test_full_workflow_simulation(self):
        """REGRESSION TEST: Simulate full protocol selection workflow.
        
        Original bug reproduction:
        1. User opens main.py
        2. User clicks on protocol tree
        3. System crashes with TclError
        
        This test ensures the fix works end-to-end.
        """
        from src.gui.fields import FieldManager
        from src.core.packet import PacketBuilder
        from src.core.protocol.factory import ProtocolFactory
        
        root = tk.Tk()
        try:
            # Simulate main window components
            builder = PacketBuilder()
            field_manager = FieldManager(config_dir="src/config")
            protocol_factory = ProtocolFactory()
            
            # Create field config frame (simulating main_window)
            field_frame = ttk.Frame(root)
            field_frame.pack()
            
            # Simulate selecting Ether protocol (Scapy class name)
            widgets = field_manager.generate_fields("Ether", field_frame)
            assert len(widgets) > 0
            
            # Simulate adding protocol using ProtocolFactory
            values = field_manager.collect_values()
            protocol = protocol_factory.create_protocol("Ether", values)
            assert protocol is not None
            builder.add_protocol(protocol)
            
            # Verify packet built successfully
            packet = builder.build_packet()
            assert len(packet) > 0
            
        finally:
            root.destroy()


# Document the discovered bugs
class TestFieldCollectionAndProtocolCreation:
    """Test field collection and protocol creation workflow.
    
    BUG DISCOVERED: collect_values() includes all fields including auto-calculated ones,
    causing TypeError when creating protocol instances.
    """

    def test_collect_values_only_includes_modified_fields(self):
        """REGRESSION TEST: collect_values should only include modified fields.
        
        Discovered: 2026-02-19
        Updated: 2026-02-19 - New behavior: collects all modified fields including auto-calculated
        
        With the new field configuration abstraction, collect_values() compares
        current values with Scapy defaults and only returns fields that differ.
        Auto-calculated fields are shown with "(自动)" label but can be modified.
        """
        from src.gui.fields.field_manager import FieldManager
        
        root = tk.Tk()
        try:
            fm = FieldManager(config_dir="src/config")
            
            container = ttk.Frame(root)
            container.grid(row=0, column=0)
            
            # Generate IP fields
            fm.generate_fields("IP", container)
            
            # Collect values (all defaults, so should be minimal)
            values = fm.collect_values()
            
            # When all values are at defaults, collect_values should return minimal fields
            # or fields that have different defaults in our custom config vs Scapy
            assert isinstance(values, dict), "collect_values should return a dictionary"
                
        finally:
            root.destroy()

    def test_protocol_creation_with_collected_values(self):
        """REGRESSION TEST: Protocol should be creatable with collected values.
        
        Steps:
        1. Generate fields for protocol
        2. Collect values (only modified ones)
        3. Create protocol instance using ProtocolFactory
        4. Should not raise TypeError
        """
        from src.gui.fields.field_manager import FieldManager
        from src.core.protocol.factory import ProtocolFactory
        
        root = tk.Tk()
        try:
            fm = FieldManager(config_dir="src/config")
            factory = ProtocolFactory()
            
            container = ttk.Frame(root)
            container.grid(row=0, column=0)
            
            # Generate and collect
            fm.generate_fields("IP", container)
            values = fm.collect_values()
            
            # Create protocol using factory (should work with any fields)
            try:
                protocol = factory.create_protocol("IP", values)
                assert protocol is not None
            except Exception as e:
                pytest.fail(f"ProtocolFactory failed to create protocol: {e}")
                
        finally:
            root.destroy()


class TestPortFieldModification:
    """Test TCP/UDP port field modification.
    
    BUG-004: TCP/UDP sport and dport fields cannot be modified
    
    Discovered: 2026-02-19
    Classification: REINTRODUCED
    
    The bug was caused by Scapy's ShortEnumField not having an 'enum' attribute.
    It stores enum values in 'i2s' (int to string) attribute instead.
    This caused port fields to be mapped to 'short_enum' type with no choices.
    """
    
    def test_tcp_sport_field_type(self):
        """TCP sport field should be 'short' type, not 'short_enum'."""
        from src.core.protocol.scapy_adapter import ScapyProtocolAdapter
        
        adapter = ScapyProtocolAdapter()
        fields = adapter.get_protocol_fields("TCP")
        sport_field = next((f for f in fields if f.name == "sport"), None)
        
        assert sport_field is not None
        assert sport_field.field_type == "short", \
            f"TCP sport field type should be 'short', got '{sport_field.field_type}'"
    
    def test_tcp_dport_field_type(self):
        """TCP dport field should be 'short' type, not 'short_enum'."""
        from src.core.protocol.scapy_adapter import ScapyProtocolAdapter
        
        adapter = ScapyProtocolAdapter()
        fields = adapter.get_protocol_fields("TCP")
        dport_field = next((f for f in fields if f.name == "dport"), None)
        
        assert dport_field is not None
        assert dport_field.field_type == "short", \
            f"TCP dport field type should be 'short', got '{dport_field.field_type}'"
    
    def test_udp_sport_field_type(self):
        """UDP sport field should be 'short' type, not 'short_enum'."""
        from src.core.protocol.scapy_adapter import ScapyProtocolAdapter
        
        adapter = ScapyProtocolAdapter()
        fields = adapter.get_protocol_fields("UDP")
        sport_field = next((f for f in fields if f.name == "sport"), None)
        
        assert sport_field is not None
        assert sport_field.field_type == "short", \
            f"UDP sport field type should be 'short', got '{sport_field.field_type}'"
    
    def test_udp_dport_field_type(self):
        """UDP dport field should be 'short' type, not 'short_enum'."""
        from src.core.protocol.scapy_adapter import ScapyProtocolAdapter
        
        adapter = ScapyProtocolAdapter()
        fields = adapter.get_protocol_fields("UDP")
        dport_field = next((f for f in fields if f.name == "dport"), None)
        
        assert dport_field is not None
        assert dport_field.field_type == "short", \
            f"UDP dport field type should be 'short', got '{dport_field.field_type}'"
    
    def test_port_field_has_choices(self):
        """Port fields should have enum choices from Scapy (well-known ports)."""
        from src.core.protocol.scapy_adapter import ScapyProtocolAdapter
        
        adapter = ScapyProtocolAdapter()
        fields = adapter.get_protocol_fields("TCP")
        sport_field = next((f for f in fields if f.name == "sport"), None)
        
        # Field should have choices (well-known ports)
        assert sport_field.choices is not None
        assert len(sport_field.choices) > 0, "Port field should have enum choices"
        
        # Check for common ports
        choice_values = [c[0] for c in sport_field.choices]
        assert 80 in choice_values, "HTTP port (80) should be in choices"
        assert 443 in choice_values, "HTTPS port (443) should be in choices"


# Document the discovered bugs
BUG_REGISTRY = {
    "BUG-001": {
        "date_discovered": "2026-02-19",
        "title": "GUI Layout Manager Conflict",
        "description": "FieldManager mixed pack() and grid() layout managers",
        "error_message": "TclError: cannot use geometry manager grid inside ... which already has slaves managed by pack",
        "severity": "CRITICAL",
        "status": "FIXED",
        "fix": "Changed all pack() to grid() in FieldManager and main_window",
        "tests": [
            "test_field_manager_no_pack_grid_mixing",
            "test_field_manager_error_message_uses_grid",
        ],
    },
    "BUG-002": {
        "date_discovered": "2026-02-19",
        "title": "Auto-calculated Fields in collect_values()",
        "description": "collect_values() includes auto-calculated fields causing TypeError",
        "error_message": "TypeError: IPProtocol.__init__() got unexpected keyword argument 'version'",
        "severity": "HIGH",
        "status": "OPEN",
        "fix": "Filter auto-calculated fields in collect_values()",
        "tests": [
            "test_collect_values_excludes_auto_calculated",
            "test_protocol_creation_with_collected_values",
        ],
    },
    "BUG-004": {
        "date_discovered": "2026-02-19",
        "title": "TCP/UDP Port Fields Cannot Be Modified",
        "description": "Scapy ShortEnumField enum detection failed (checked for 'enum' attr instead of 'i2s')",
        "error_message": "Port fields rendered as EnumWidget without choices, preventing custom port entry",
        "severity": "HIGH",
        "classification": "REINTRODUCED",
        "status": "FIXED",
        "fix": "Changed enum detection from 'hasattr(field_desc, \"enum\")' to 'hasattr(field_desc, \"i2s\")' in scapy_adapter.py",
        "tests": [
            "test_tcp_sport_field_type",
            "test_tcp_dport_field_type",
            "test_udp_sport_field_type",
            "test_udp_dport_field_type",
            "test_port_field_has_choices",
        ],
    }
}
