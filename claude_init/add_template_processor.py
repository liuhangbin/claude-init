#!/usr/bin/env python3
"""
Add Template Processor for Claude Init
Implements the /add_template command functionality
"""

import json
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse

from .template_processor import TemplateProcessor
from .templates.template_registry import TemplateMetadata


class AddTemplateProcessor:
    """Processes the /add_template command for Claude Init."""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.templates_dir = project_root / "claude_init" / "templates"
        self.processor = TemplateProcessor(self.templates_dir)
        
    def process_add_template_command(self, file_path: str, source_url: str,
                                   author: Optional[str] = None,
                                   license: Optional[str] = None,
                                   description: Optional[str] = None) -> Dict[str, any]:
        """
        Process the /add_template command.
        
        Args:
            file_path: Path to the downloaded template file
            source_url: Original source URL
            author: Optional author override
            license: Optional license information
            description: Optional description override
            
        Returns:
            Dictionary with processing results
        """
        try:
            # 1. Validate inputs
            template_path = Path(file_path)
            if not template_path.exists():
                return {"success": False, "error": f"File not found: {file_path}"}
            
            # 2. Read template content
            try:
                content = template_path.read_text(encoding='utf-8')
            except Exception as e:
                return {"success": False, "error": f"Could not read file: {e}"}
            
            # 3. Extract metadata from URL
            extracted_author = author or self._extract_author_from_url(source_url)
            extracted_license = license or "Unknown"
            
            # 4. Analyze template content
            analysis = self.processor.analyze_and_categorize(source_url, content)
            
            # 5. Generate description if not provided
            if not description:
                description = self._generate_description(content, analysis, source_url)
            
            # 6. Create metadata
            metadata = TemplateMetadata(
                name=self._generate_template_name(template_path, extracted_author),
                author=extracted_author,
                license=extracted_license,
                description=description,
                category=analysis['suggested_category'],
                template_type=analysis['template_type'],
                project_types=analysis['detected_project_types'],
                source_url=source_url,
                tags=self._generate_tags(content, analysis)
            )
            
            # 7. Process template
            template_id = self.processor.process_url_template(
                source_url, content, extracted_author, extracted_license,
                description, analysis['detected_project_types']
            )
            
            # 8. Update README
            self._update_readme()
            
            return {
                "success": True,
                "template_id": template_id,
                "metadata": metadata,
                "analysis": analysis,
                "file_location": self._get_template_file_path(template_id, metadata.category)
            }
            
        except Exception as e:
            return {"success": False, "error": f"Processing failed: {e}"}
    
    def _extract_author_from_url(self, url: str) -> str:
        """Extract author from GitHub/Gist URL."""
        try:
            parsed = urlparse(url)
            
            if 'github.com' in parsed.netloc:
                # Extract username from GitHub URL
                path_parts = parsed.path.strip('/').split('/')
                if len(path_parts) >= 1:
                    return path_parts[0]
            elif 'gist.github.com' in parsed.netloc:
                # Extract username from Gist URL
                path_parts = parsed.path.strip('/').split('/')
                if len(path_parts) >= 1:
                    return path_parts[0]
            
            # Fallback: extract domain name
            return parsed.netloc.split('.')[0]
            
        except Exception:
            return "unknown"
    
    def _generate_template_name(self, file_path: Path, author: str) -> str:
        """Generate a descriptive template name."""
        base_name = file_path.stem
        
        # Clean up common prefixes/suffixes
        base_name = re.sub(r'^(claude[-_]?)', '', base_name, flags=re.IGNORECASE)
        base_name = re.sub(r'([-_]?claude)$', '', base_name, flags=re.IGNORECASE)
        
        # Convert to title case
        name = base_name.replace('-', ' ').replace('_', ' ').title()
        
        # Add context based on file type
        if 'claude' in file_path.name.lower():
            if not name.endswith('CLAUDE.md'):
                name += " CLAUDE.md"
        elif 'command' in file_path.name.lower() or file_path.parent.name == 'commands':
            if not name.endswith('Command'):
                name += " Command"
        
        return name
    
    def _generate_description(self, content: str, analysis: Dict, url: str) -> str:
        """Generate description based on content analysis."""
        template_type = analysis['template_type']
        project_types = analysis['detected_project_types']
        
        # Base description templates
        if template_type == 'claude_md':
            base = "Comprehensive development guidelines for Claude Code"
        elif template_type == 'command':
            base = "Claude command for"
        elif template_type == 'config':
            base = "Configuration template for"
        else:
            base = "Template for"
        
        # Add project type context
        if project_types and project_types != ['generic']:
            type_str = ', '.join(project_types).title()
            base += f" featuring {type_str}"
        
        # Extract key features from content
        features = self._extract_key_features(content)
        if features:
            base += f" with {', '.join(features[:3])}"  # Limit to 3 features
        
        return base
    
    def _extract_key_features(self, content: str) -> List[str]:
        """Extract key features mentioned in content."""
        content_lower = content.lower()
        features = []
        
        # Technology keywords
        tech_features = {
            'testing': ['test', 'pytest', 'jest', 'testing'],
            'type checking': ['type', 'mypy', 'typescript'],
            'formatting': ['format', 'black', 'prettier', 'ruff'],
            'linting': ['lint', 'eslint', 'flake8'],
            'automation': ['automat', 'ci/cd', 'workflow'],
            'docker': ['docker', 'container'],
            'git hooks': ['pre-commit', 'git hook'],
            'package management': ['npm', 'pip', 'cargo', 'uv'],
            'documentation': ['doc', 'readme', 'changelog'],
        }
        
        for feature, keywords in tech_features.items():
            if any(keyword in content_lower for keyword in keywords):
                features.append(feature)
        
        return features
    
    def _generate_tags(self, content: str, analysis: Dict) -> List[str]:
        """Generate relevant tags for the template."""
        tags = []
        
        # Add project types as tags
        if analysis['detected_project_types']:
            tags.extend(analysis['detected_project_types'])
        
        # Add template type
        if analysis['template_type'] != 'unknown':
            tags.append(analysis['template_type'].replace('_', '-'))
        
        # Technology-specific tags
        content_lower = content.lower()
        tech_tags = {
            'testing': ['test', 'pytest', 'jest'],
            'automation': ['automat', 'ci', 'workflow'],
            'documentation': ['doc', 'changelog', 'readme'],
            'formatting': ['format', 'black', 'prettier'],
            'linting': ['lint', 'eslint', 'flake8'],
            'type-checking': ['type', 'mypy', 'typescript'],
            'git': ['git', 'commit', 'hook'],
            'build': ['build', 'make', 'cmake'],
            'deployment': ['deploy', 'docker', 'container'],
            'package-management': ['npm', 'pip', 'cargo'],
        }
        
        for tag, keywords in tech_tags.items():
            if any(keyword in content_lower for keyword in keywords):
                tags.append(tag)
        
        # Remove duplicates and limit
        return list(set(tags))[:10]
    
    def _get_template_file_path(self, template_id: str, category: str) -> Optional[str]:
        """Get the path where the template file was saved."""
        category_dir = self.templates_dir / category
        
        # Find the file with matching template_id
        for file_path in category_dir.glob(f"{template_id}.*"):
            return str(file_path.relative_to(self.project_root))
        
        return None
    
    def _update_readme(self) -> None:
        """Update README.md with latest template information."""
        readme_path = self.project_root / "README.md"
        
        if not readme_path.exists():
            return
        
        # Generate new templates section
        new_section = self.processor.generate_readme_templates_section()
        
        # Read current README
        content = readme_path.read_text(encoding='utf-8')
        
        # Replace templates section
        start_marker = "<!-- TEMPLATES_SECTION_START -->"
        end_marker = "<!-- TEMPLATES_SECTION_END -->"
        
        start_idx = content.find(start_marker)
        end_idx = content.find(end_marker)
        
        if start_idx != -1 and end_idx != -1:
            new_content = (
                content[:start_idx + len(start_marker)] +
                "\n" + new_section + "\n" +
                content[end_idx:]
            )
            readme_path.write_text(new_content, encoding='utf-8')


def format_add_template_result(result: Dict[str, any]) -> str:
    """Format the result of add_template command for display."""
    if not result["success"]:
        return f"❌ Template Addition Failed!\n\nError: {result['error']}"
    
    metadata = result["metadata"]
    analysis = result["analysis"]
    
    return f"""✅ Template Added Successfully!

📂 Category: {metadata.category}
🏷️  Template ID: {result['template_id']}
📄 File: {result['file_location']}
🔗 Source: {metadata.source_url}
👤 Author: {metadata.author}
📝 Description: {metadata.description}
🏗️  Project Types: {', '.join(metadata.project_types)}
🏷️  Tags: {', '.join(metadata.tags)}

Template has been added to the Claude Init collection and documentation updated."""


# CLI function for direct usage
def add_template_cli():
    """Command-line interface for add_template command."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Add template to Claude Init collection")
    parser.add_argument("file_path", help="Path to template file")
    parser.add_argument("source_url", help="Source URL of template")
    parser.add_argument("--author", help="Template author")
    parser.add_argument("--license", help="License information")
    parser.add_argument("--description", help="Template description")
    parser.add_argument("--project-root", default=".", help="Project root directory")
    
    args = parser.parse_args()
    
    processor = AddTemplateProcessor(Path(args.project_root))
    result = processor.process_add_template_command(
        args.file_path, args.source_url, args.author, args.license, args.description
    )
    
    print(format_add_template_result(result))


if __name__ == "__main__":
    add_template_cli()