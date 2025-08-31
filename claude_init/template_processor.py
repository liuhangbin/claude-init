"""
Template processor for analyzing and categorizing Claude configuration templates from URLs.
"""

import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse

from .templates.template_registry import (
    TemplateRegistry, TemplateMetadata, analyze_template_content, 
    create_template_from_url
)


class TemplateProcessor:
    """Processes and categorizes templates from various sources."""
    
    def __init__(self, templates_dir: Path):
        self.templates_dir = templates_dir
        self.registry = TemplateRegistry(templates_dir)
    
    def process_url_template(self, url: str, content: str, author: str, 
                           license: str, description: str, 
                           project_types: List[str]) -> str:
        """
        Process a template from URL content.
        
        Args:
            url: Source URL
            content: Template content
            author: Template author
            license: License information
            description: Template description
            project_types: Supported project types
        
        Returns:
            Template ID for the processed template
        """
        # Analyze content to determine template type
        template_type = analyze_template_content(content, url)
        
        # Determine category based on type and source
        category = self._determine_category(url, template_type)
        
        # Create metadata
        metadata = create_template_from_url(url, author, license, description, project_types, category)
        metadata.template_type = template_type
        
        # Generate unique template ID
        template_id = self._generate_template_id(metadata.name, url)
        
        # Save template file
        template_path = self._save_template_file(template_id, content, category, template_type)
        
        # Register template
        self.registry.register_template(template_id, metadata)
        
        return template_id
    
    def _determine_category(self, url: str, template_type: str) -> str:
        """Determine template category based on URL and type."""
        # Official Anthropic templates
        if 'anthropic' in url.lower() or 'claude' in url.lower():
            return 'official'
        
        # Community templates
        if 'github.com' in url.lower():
            return 'community'
        
        # Category based on template type
        if template_type == 'claude_md':
            return 'claude_md'
        elif template_type == 'command':
            return 'commands'
        elif template_type == 'config':
            return 'styles'
        else:
            return 'examples'
    
    def _generate_template_id(self, name: str, url: str) -> str:
        """Generate unique template ID."""
        # Clean name for ID
        clean_name = re.sub(r'[^a-zA-Z0-9_-]', '_', name.lower())
        clean_name = re.sub(r'_+', '_', clean_name).strip('_')
        
        # Add URL hash for uniqueness
        url_hash = str(hash(url))[-6:]
        
        return f"{clean_name}_{url_hash}"
    
    def _save_template_file(self, template_id: str, content: str, 
                          category: str, template_type: str) -> Path:
        """Save template content to appropriate file."""
        # Determine file extension
        if template_type == 'claude_md':
            extension = '.md'
        elif template_type == 'command':
            extension = '.py' if 'def ' in content else '.sh'
        elif template_type == 'config':
            if 'json' in content:
                extension = '.json'
            elif 'yaml' in content or 'yml' in content:
                extension = '.yaml'
            else:
                extension = '.txt'
        else:
            extension = '.md'
        
        # Create category directory
        category_dir = self.templates_dir / category
        category_dir.mkdir(exist_ok=True)
        
        # Save file
        template_path = category_dir / f"{template_id}{extension}"
        template_path.write_text(content, encoding='utf-8')
        
        return template_path
    
    def analyze_and_categorize(self, url: str, content: str) -> Dict[str, str]:
        """
        Analyze template content and provide categorization suggestions.
        
        Returns:
            Dictionary with analysis results
        """
        template_type = analyze_template_content(content, url)
        category = self._determine_category(url, template_type)
        
        # Detect project types from content
        project_types = self._detect_project_types(content)
        
        # Extract potential metadata from content
        metadata_hints = self._extract_metadata_hints(content)
        
        return {
            'template_type': template_type,
            'suggested_category': category,
            'detected_project_types': project_types,
            'metadata_hints': metadata_hints
        }
    
    def _detect_project_types(self, content: str) -> List[str]:
        """Detect project types from template content."""
        content_lower = content.lower()
        detected_types = []
        
        # Language-specific indicators
        indicators = {
            'python': ['python', 'pip', 'pytest', 'django', 'flask', 'fastapi', '.py', 'requirements.txt'],
            'javascript': ['javascript', 'npm', 'node', 'jest', 'react', 'vue', '.js', 'package.json'],
            'typescript': ['typescript', 'tsc', 'ts-node', '.ts', '.tsx', 'tsconfig'],
            'rust': ['rust', 'cargo', 'rustc', '.rs', 'cargo.toml'],
            'go': ['golang', 'go build', 'go test', '.go', 'go.mod'],
            'java': ['java', 'maven', 'gradle', '.java', 'pom.xml'],
            'csharp': ['c#', 'csharp', 'dotnet', '.cs', '.csproj'],
            'cpp': ['c++', 'cpp', 'cmake', '.cpp', '.hpp'],
            'ruby': ['ruby', 'gem', 'rails', '.rb', 'gemfile'],
            'php': ['php', 'composer', '.php', 'composer.json'],
            'swift': ['swift', 'xcode', '.swift', 'package.swift'],
            'kotlin': ['kotlin', '.kt', '.kts'],
            'scala': ['scala', 'sbt', '.scala'],
            'r': ['r language', 'rstudio', '.r', '.rmd'],
            'matlab': ['matlab', '.m', '.mat'],
            'shell': ['bash', 'shell', 'zsh', '.sh', '.bash'],
        }
        
        for project_type, keywords in indicators.items():
            if any(keyword in content_lower for keyword in keywords):
                detected_types.append(project_type)
        
        return detected_types if detected_types else ['generic']
    
    def _extract_metadata_hints(self, content: str) -> Dict[str, str]:
        """Extract potential metadata from content."""
        hints = {}
        
        # Look for author information
        author_patterns = [
            r'author[:\s]+([^\n\r]+)',
            r'by[:\s]+([^\n\r]+)',
            r'created by[:\s]+([^\n\r]+)',
            r'@author[:\s]+([^\n\r]+)'
        ]
        
        for pattern in author_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                hints['suggested_author'] = match.group(1).strip()
                break
        
        # Look for license information
        license_patterns = [
            r'license[:\s]+([^\n\r]+)',
            r'licensed under[:\s]+([^\n\r]+)',
            r'@license[:\s]+([^\n\r]+)'
        ]
        
        for pattern in license_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                hints['suggested_license'] = match.group(1).strip()
                break
        
        # Look for description in comments or headers
        description_patterns = [
            r'#\s*([^\n\r]+)',  # Markdown headers
            r'//\s*([^\n\r]+)',  # Single line comments
            r'/\*\s*([^*]+)\*/',  # Multi-line comments
            r'"""\s*([^"]+)"""',  # Python docstrings
        ]
        
        descriptions = []
        for pattern in description_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE | re.DOTALL)
            for match in matches[:3]:  # Take first 3 matches
                clean_desc = re.sub(r'\s+', ' ', match.strip())
                if len(clean_desc) > 10 and len(clean_desc) < 200:
                    descriptions.append(clean_desc)
        
        if descriptions:
            hints['suggested_description'] = descriptions[0]
        
        return hints
    
    def list_templates(self) -> List[Tuple[str, TemplateMetadata]]:
        """List all registered templates."""
        return self.registry.list_templates()
    
    def get_template_content(self, template_id: str) -> Optional[str]:
        """Get template content by ID."""
        metadata = self.registry.get_template(template_id)
        if not metadata:
            return None
        
        # Find template file
        for category_dir in self.templates_dir.iterdir():
            if category_dir.is_dir():
                for file_path in category_dir.glob(f"{template_id}.*"):
                    return file_path.read_text(encoding='utf-8')
        
        return None
    
    def generate_readme_templates_section(self) -> str:
        """Generate templates section for README."""
        return self.registry.generate_readme_section()