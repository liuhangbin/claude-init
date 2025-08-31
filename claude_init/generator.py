"""
Configuration generator module.
Generates Claude configuration files and project-specific settings.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime

from .config import ConfigManager


class ConfigGenerator:
    """Generates Claude configuration files and related settings."""
    
    def __init__(self, project_path: Path, config: Dict[str, Any]):
        self.project_path = project_path
        self.config = config
        self.config_manager = ConfigManager()
        self.generated_files = []
    
    def generate_all(self) -> List[str]:
        """Generate all requested configuration files."""
        self.generated_files = []
        
        if self.config.get('create_claude_md', True):
            self._generate_claude_md()
        
        if self.config.get('create_vscode_settings', True):
            self._generate_vscode_settings()
        
        if self.config.get('include_gitignore_rules', True):
            self._update_gitignore()
        
        if self.config.get('setup_pre_commit', False):
            self._generate_pre_commit_config()
        
        if self.config.get('code_style') and self.config['code_style'] != 'none':
            self._generate_code_style_config()
        
        return self.generated_files
    
    def preview_changes(self) -> None:
        """Preview what files would be created/modified."""
        print("Files that would be created/modified:")
        
        if self.config.get('create_claude_md', True):
            print("  📄 CLAUDE.md")
        
        if self.config.get('create_vscode_settings', True):
            print("  🔧 .vscode/settings.json")
            print("  🔧 .vscode/tasks.json")
        
        if self.config.get('include_gitignore_rules', True):
            gitignore_path = self.project_path / '.gitignore'
            if gitignore_path.exists():
                print("  📝 .gitignore (update)")
            else:
                print("  📄 .gitignore (create)")
        
        if self.config.get('setup_pre_commit', False):
            print("  🪝 .pre-commit-config.yaml")
        
        if self.config.get('code_style') and self.config['code_style'] != 'none':
            style_files = self._get_style_config_files()
            for file in style_files:
                print(f"  ⚙️  {file}")
    
    def _generate_claude_md(self) -> None:
        """Generate CLAUDE.md file with project-specific configuration."""
        template = self.config_manager.get_claude_md_template(
            self.config['project_type']
        )
        
        # Replace template variables
        content = template.format(
            project_name=self.config['project_name'],
            project_type=self.config['project_type'].title(),
            date=datetime.now().strftime('%Y-%m-%d'),
            **self._get_template_variables()
        )
        
        claude_md_path = self.project_path / 'CLAUDE.md'
        claude_md_path.write_text(content, encoding='utf-8')
        self.generated_files.append('CLAUDE.md')
    
    def _generate_vscode_settings(self) -> None:
        """Generate VS Code settings and tasks."""
        vscode_dir = self.project_path / '.vscode'
        vscode_dir.mkdir(exist_ok=True)
        
        # Generate settings.json
        settings = self.config_manager.get_vscode_settings(
            self.config['project_type']
        )
        
        settings_path = vscode_dir / 'settings.json'
        with open(settings_path, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=2)
        
        self.generated_files.append('.vscode/settings.json')
        
        # Generate tasks.json
        tasks = self.config_manager.get_vscode_tasks(
            self.config['project_type']
        )
        
        if tasks:
            tasks_path = vscode_dir / 'tasks.json'
            with open(tasks_path, 'w', encoding='utf-8') as f:
                json.dump(tasks, f, indent=2)
            
            self.generated_files.append('.vscode/tasks.json')
    
    def _update_gitignore(self) -> None:
        """Add Claude-specific rules to .gitignore."""
        gitignore_path = self.project_path / '.gitignore'
        
        claude_rules = [
            "",
            "# Claude-specific files",
            ".claude/",
            "*.claude.tmp",
            ".claude_history",
            ""
        ]
        
        # Add project-type specific rules
        if self.config['project_type'] == 'python':
            claude_rules.extend([
                "# Python virtual environments",
                ".venv/",
                "venv/",
                "__pycache__/",
                "*.pyc",
                ""
            ])
        elif self.config['project_type'] in ['javascript', 'typescript']:
            claude_rules.extend([
                "# Node.js",
                "node_modules/",
                "npm-debug.log*",
                ".npm",
                ""
            ])
        
        if gitignore_path.exists():
            existing_content = gitignore_path.read_text(encoding='utf-8')
            if "# Claude-specific files" not in existing_content:
                with open(gitignore_path, 'a', encoding='utf-8') as f:
                    f.write('\n'.join(claude_rules))
                self.generated_files.append('.gitignore (updated)')
        else:
            gitignore_path.write_text('\n'.join(claude_rules), encoding='utf-8')
            self.generated_files.append('.gitignore')
    
    def _generate_pre_commit_config(self) -> None:
        """Generate pre-commit configuration."""
        pre_commit_config = self.config_manager.get_pre_commit_config(
            self.config['project_type']
        )
        
        if pre_commit_config:
            config_path = self.project_path / '.pre-commit-config.yaml'
            config_path.write_text(pre_commit_config, encoding='utf-8')
            self.generated_files.append('.pre-commit-config.yaml')
    
    def _generate_code_style_config(self) -> None:
        """Generate code style configuration files."""
        style_tool = self.config['code_style']
        
        configs = self.config_manager.get_code_style_config(
            self.config['project_type'],
            style_tool
        )
        
        for filename, content in configs.items():
            config_path = self.project_path / filename
            
            if filename.endswith('.json'):
                with open(config_path, 'w', encoding='utf-8') as f:
                    json.dump(content, f, indent=2)
            else:
                config_path.write_text(content, encoding='utf-8')
            
            self.generated_files.append(filename)
    
    def _get_style_config_files(self) -> List[str]:
        """Get list of style configuration files that would be created."""
        style_tool = self.config.get('code_style')
        if not style_tool or style_tool == 'none':
            return []
        
        configs = self.config_manager.get_code_style_config(
            self.config['project_type'],
            style_tool
        )
        
        return list(configs.keys())
    
    def _get_template_variables(self) -> Dict[str, str]:
        """Get template variables for CLAUDE.md generation."""
        variables = {
            'build_command': 'make build',
            'test_command': 'make test',
            'lint_command': 'make lint',
            'format_command': 'make format',
        }
        
        # Project-type specific commands
        if self.config['project_type'] == 'python':
            variables.update({
                'build_command': 'pip install -e .',
                'test_command': 'pytest',
                'lint_command': 'flake8 .',
                'format_command': 'black .',
            })
            
            if self.config.get('code_style') == 'ruff':
                variables.update({
                    'lint_command': 'ruff check .',
                    'format_command': 'ruff format .',
                })
        
        elif self.config['project_type'] in ['javascript', 'typescript']:
            variables.update({
                'build_command': 'npm run build',
                'test_command': 'npm test',
                'lint_command': 'npm run lint',
                'format_command': 'npm run format',
            })
        
        elif self.config['project_type'] == 'rust':
            variables.update({
                'build_command': 'cargo build',
                'test_command': 'cargo test',
                'lint_command': 'cargo clippy',
                'format_command': 'cargo fmt',
            })
        
        elif self.config['project_type'] == 'go':
            variables.update({
                'build_command': 'go build',
                'test_command': 'go test ./...',
                'lint_command': 'golangci-lint run',
                'format_command': 'go fmt ./...',
            })
        
        elif self.config['project_type'] == 'java':
            if 'maven' in str(self.project_path):
                variables.update({
                    'build_command': 'mvn compile',
                    'test_command': 'mvn test',
                    'lint_command': 'mvn checkstyle:check',
                    'format_command': 'mvn fmt:format',
                })
            else:  # Gradle
                variables.update({
                    'build_command': './gradlew build',
                    'test_command': './gradlew test',
                    'lint_command': './gradlew checkstyleMain',
                    'format_command': './gradlew spotlessApply',
                })
        
        return variables