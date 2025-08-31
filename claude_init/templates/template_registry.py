"""
Template registry for managing and organizing Claude configuration templates.
Tracks metadata for community-contributed and official templates.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Union
from pathlib import Path
import json
from datetime import datetime


@dataclass
class TemplateMetadata:
    """Metadata for a Claude configuration template."""
    name: str
    author: str
    license: str
    description: str
    category: str  # 'claude_md', 'commands', 'official', 'community', 'examples'
    template_type: str  # 'claude_md', 'command', 'config', 'mixed'
    project_types: List[str]  # Project types this template supports
    source_url: Optional[str] = None
    version: str = "1.0.0"
    created_date: Optional[str] = None
    tags: List[str] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if self.created_date is None:
            self.created_date = datetime.now().isoformat()


class TemplateRegistry:
    """Registry for managing Claude configuration templates."""
    
    def __init__(self, templates_dir: Path):
        self.templates_dir = templates_dir
        self.registry_file = templates_dir / "registry.json"
        self.templates: Dict[str, TemplateMetadata] = {}
        self._load_registry()
    
    def _load_registry(self) -> None:
        """Load template registry from JSON file."""
        if self.registry_file.exists():
            try:
                with open(self.registry_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                for template_id, template_data in data.items():
                    self.templates[template_id] = TemplateMetadata(**template_data)
                    
            except (json.JSONDecodeError, TypeError, ValueError) as e:
                print(f"Warning: Could not load template registry: {e}")
    
    def _save_registry(self) -> None:
        """Save template registry to JSON file."""
        data = {}
        for template_id, template in self.templates.items():
            data[template_id] = {
                'name': template.name,
                'author': template.author,
                'license': template.license,
                'description': template.description,
                'category': template.category,
                'template_type': template.template_type,
                'project_types': template.project_types,
                'source_url': template.source_url,
                'version': template.version,
                'created_date': template.created_date,
                'tags': template.tags
            }
        
        self.registry_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.registry_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def register_template(self, template_id: str, metadata: TemplateMetadata) -> None:
        """Register a new template with metadata."""
        self.templates[template_id] = metadata
        self._save_registry()
    
    def get_template(self, template_id: str) -> Optional[TemplateMetadata]:
        """Get template metadata by ID."""
        return self.templates.get(template_id)
    
    def list_templates(self, category: Optional[str] = None, 
                      template_type: Optional[str] = None,
                      project_type: Optional[str] = None) -> List[tuple]:
        """
        List templates with optional filtering.
        
        Returns:
            List of (template_id, metadata) tuples
        """
        filtered = []
        
        for template_id, metadata in self.templates.items():
            # Filter by category
            if category and metadata.category != category:
                continue
            
            # Filter by template type
            if template_type and metadata.template_type != template_type:
                continue
            
            # Filter by project type
            if project_type and project_type not in metadata.project_types:
                continue
            
            filtered.append((template_id, metadata))
        
        return sorted(filtered, key=lambda x: x[1].name)
    
    def get_categories(self) -> List[str]:
        """Get all template categories."""
        categories = set(template.category for template in self.templates.values())
        return sorted(categories)
    
    def get_template_types(self) -> List[str]:
        """Get all template types."""
        types = set(template.template_type for template in self.templates.values())
        return sorted(types)
    
    def search_templates(self, query: str) -> List[tuple]:
        """
        Search templates by name, description, or tags.
        
        Returns:
            List of (template_id, metadata) tuples
        """
        query_lower = query.lower()
        results = []
        
        for template_id, metadata in self.templates.items():
            # Search in name
            if query_lower in metadata.name.lower():
                results.append((template_id, metadata))
                continue
            
            # Search in description
            if query_lower in metadata.description.lower():
                results.append((template_id, metadata))
                continue
            
            # Search in tags
            if any(query_lower in tag.lower() for tag in metadata.tags):
                results.append((template_id, metadata))
                continue
        
        return sorted(results, key=lambda x: x[1].name)
    
    def get_templates_by_type(self, project_type: str) -> List[str]:
        """Get template IDs for templates that support a specific project type."""
        matching_templates = []
        
        for template_id, metadata in self.templates.items():
            if (metadata.template_type == 'claude_md' and 
                (project_type in metadata.project_types or 'generic' in metadata.project_types)):
                matching_templates.append(template_id)
        
        return matching_templates
    
    def get_commands_by_type(self, project_type: str, exclude_internal: bool = True) -> List[str]:
        """Get command IDs for commands that support a specific project type.
        
        Args:
            project_type: The project type to filter by
            exclude_internal: If True, exclude internal/system commands (default: True)
        """
        matching_commands = []
        
        # Internal commands that should not be shown to regular users
        internal_commands = {'add_template_command_claudeinit'}
        
        for template_id, metadata in self.templates.items():
            # Skip internal commands if exclude_internal is True
            if exclude_internal and template_id in internal_commands:
                continue
                
            if (metadata.template_type == 'command' and 
                (project_type in metadata.project_types or 'generic' in metadata.project_types)):
                matching_commands.append(template_id)
        
        return matching_commands
    
    def generate_readme_section(self) -> str:
        """Generate README section documenting all templates."""
        sections = []
        
        # Group templates by category
        categories = self.get_categories()
        
        for category in categories:
            category_templates = self.list_templates(category=category)
            if not category_templates:
                continue
            
            category_title = category.replace('_', ' ').title()
            sections.append(f"### {category_title}\n")
            
            for template_id, metadata in category_templates:
                # Format project types
                project_types = ", ".join(metadata.project_types) if metadata.project_types else "All"
                
                # Template entry
                template_entry = f"""
**{metadata.name}**
- **Author:** {metadata.author}
- **License:** {metadata.license}
- **Project Types:** {project_types}
- **Description:** {metadata.description}
"""
                
                if metadata.source_url:
                    template_entry += f"- **Source:** {metadata.source_url}\n"
                
                if metadata.tags:
                    template_entry += f"- **Tags:** {', '.join(metadata.tags)}\n"
                
                sections.append(template_entry)
        
        return "\n".join(sections)
    
    def export_template_list(self, format_type: str = "markdown") -> str:
        """Export template list in various formats."""
        if format_type == "markdown":
            return self.generate_readme_section()
        elif format_type == "json":
            return json.dumps({
                template_id: {
                    'name': metadata.name,
                    'author': metadata.author,
                    'license': metadata.license,
                    'description': metadata.description,
                    'category': metadata.category,
                    'project_types': metadata.project_types
                }
                for template_id, metadata in self.templates.items()
            }, indent=2)
        else:
            raise ValueError(f"Unsupported format: {format_type}")


def analyze_template_content(content: str, file_path: str) -> str:
    """
    Analyze template content to determine its type.
    
    Args:
        content: File content to analyze
        file_path: Path to the file
    
    Returns:
        Template type: 'claude_md', 'command', 'config', 'mixed'
    """
    content_lower = content.lower()
    
    # Check if it's a CLAUDE.md file
    if 'claude.md' in file_path.lower() or any(marker in content for marker in [
        '# claude', '## claude', 'claude configuration', 'claude code'
    ]):
        return 'claude_md'
    
    # Check if it contains command definitions
    if any(marker in content_lower for marker in [
        'def ', 'function ', 'command:', 'commands:', 'scripts:'
    ]):
        return 'command'
    
    # Check if it's a configuration file
    config_indicators = [
        '.json', '.yaml', '.yml', '.toml', '.ini', '.conf',
        'settings', 'config', 'configuration'
    ]
    if any(indicator in file_path.lower() for indicator in config_indicators):
        return 'config'
    
    # Check for mixed content
    if any(marker in content_lower for marker in [
        'claude', 'command', 'config', 'setup'
    ]):
        return 'mixed'
    
    return 'unknown'


def create_template_from_url(url: str, author: str, license: str, 
                           description: str, project_types: List[str],
                           category: str = 'community') -> TemplateMetadata:
    """
    Create template metadata from URL analysis.
    
    Args:
        url: Source URL of the template
        author: Template author
        license: License type
        description: Template description
        project_types: Supported project types
        category: Template category
    
    Returns:
        TemplateMetadata object
    """
    # Extract name from URL
    name = url.split('/')[-1] if '/' in url else url
    if name.endswith('.md'):
        name = name[:-3]
    
    return TemplateMetadata(
        name=name.replace('_', ' ').replace('-', ' ').title(),
        author=author,
        license=license,
        description=description,
        category=category,
        template_type='unknown',  # Will be determined after content analysis
        project_types=project_types,
        source_url=url
    )