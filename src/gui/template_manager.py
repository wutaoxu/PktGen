"""Template manager for packet templates."""

import json
import os
from typing import Any, Dict, List, Optional


class TemplateManager:
    """
    Manages packet templates for quick configuration.
    
    Templates are stored in JSON files under config/templates/
    """
    
    def __init__(self, templates_dir: str = 'src/config/templates'):
        self.templates_dir = templates_dir
        self.templates: Dict[str, Dict] = {}
        self._load_templates()
    
    def _load_templates(self) -> None:
        """Load all template files from templates directory."""
        if not os.path.exists(self.templates_dir):
            return
        
        for filename in os.listdir(self.templates_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.templates_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        if 'templates' in data:
                            for template in data['templates']:
                                template_id = template.get('id')
                                if template_id:
                                    self.templates[template_id] = template
                except (json.JSONDecodeError, IOError) as e:
                    print(f"Error loading template {filename}: {e}")
    
    def get_template(self, template_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific template by ID.
        
        Returns:
            Template dictionary or None if not found
        """
        return self.templates.get(template_id)
    
    def get_all_templates(self) -> List[Dict[str, Any]]:
        """Get all available templates."""
        return list(self.templates.values())
    
    def get_templates_by_category(self, category: str) -> List[Dict[str, Any]]:
        """Get templates filtered by category."""
        return [
            t for t in self.templates.values() 
            if t.get('category') == category
        ]
    
    def get_categories(self) -> List[str]:
        """Get all unique categories."""
        categories = set()
        for template in self.templates.values():
            cat = template.get('category', '未分类')
            categories.add(cat)
        return sorted(list(categories))
    
    def apply_template(self, template_id: str, packet_builder) -> bool:
        """
        Apply a template to a packet builder.
        
        Args:
            template_id: ID of template to apply
            packet_builder: PacketBuilder instance
            
        Returns:
            True if successful, False otherwise
        """
        template = self.get_template(template_id)
        if not template:
            return False
        
        try:
            protocols = template.get('protocols', [])
            
            # Clear existing
            packet_builder.clear()
            
            # Add protocols from template
            for proto_config in protocols:
                protocol_name = proto_config.get('name')
                fields = proto_config.get('fields', {})
                
                # Create protocol instance
                protocol = self._create_protocol(protocol_name, fields)
                if protocol:
                    packet_builder.add_protocol(protocol)
            
            return True
            
        except Exception as e:
            print(f"Error applying template: {e}")
            return False
    
    def _create_protocol(self, name: str, fields: Dict[str, Any]):
        """Create a protocol instance from name and fields."""
        # Import here to avoid circular imports
        from src.core.protocol.ethernet import (
            EthernetProtocol, IPProtocol, TCPProtocol, UDPProtocol
        )
        from src.core.protocol.vxlan import VXLANProtocol
        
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
    
    def save_template(self, template_id: str, name: str, 
                     description: str, protocols: List[Dict],
                     category: str = '自定义') -> bool:
        """
        Save a new template.
        
        Args:
            template_id: Unique ID for the template
            name: Display name
            description: Template description
            protocols: List of protocol configurations
            category: Template category
            
        Returns:
            True if saved successfully
        """
        template = {
            'id': template_id,
            'name': name,
            'description': description,
            'category': category,
            'protocols': protocols
        }
        
        # Add to memory
        self.templates[template_id] = template
        
        # Save to file
        filepath = os.path.join(self.templates_dir, 'custom.json')
        
        try:
            os.makedirs(self.templates_dir, exist_ok=True)
            
            # Load existing custom templates
            custom_templates = []
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    custom_templates = data.get('templates', [])
            
            # Remove existing template with same ID
            custom_templates = [t for t in custom_templates if t.get('id') != template_id]
            
            # Add new template
            custom_templates.append(template)
            
            # Save back
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump({'templates': custom_templates}, f, indent=2, ensure_ascii=False)
            
            return True
            
        except Exception as e:
            print(f"Error saving template: {e}")
            return False
