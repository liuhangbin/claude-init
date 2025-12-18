#!/usr/bin/env python3
"""
Interactive configuration system for Claude Init.
Handles the complete workflow for both empty and existing projects.
"""

import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .detector import ProjectDetector
from .templates.template_registry import TemplateRegistry


class InteractiveConfig:
    """Interactive configuration wizard for Claude Init setup."""
    
    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.detector = ProjectDetector(project_path)
        self.template_registry = TemplateRegistry(Path(__file__).parent / "templates")
        self.config = {}
        
    def run_configuration_wizard(self) -> Dict[str, any]:
        """Run the complete interactive configuration wizard."""
        print(f"\n🚀 Claude Init Configuration Wizard")
        print(f"📁 Project path: {self.project_path}")
        
        # Step 1: Determine project status
        is_empty = self.detector.is_empty_project()
        print(f"\n📊 Project status: {'Empty project' if is_empty else 'Existing project'}")
        
        if is_empty:
            return self._configure_empty_project()
        else:
            return self._configure_existing_project()
    
    def _configure_empty_project(self) -> Dict[str, any]:
        """Configure a new/empty project."""
        config = {
            'project_status': 'empty',
            'version_control': None,
            'project_type': None,
            'package_manager': None,
            'claude_style': 'normal',
            'selected_templates': [],
            'selected_commands': []
        }
        
        # Step 1: Version control setup
        config['version_control'] = self._choose_version_control()
        
        # Step 2: Programming language selection
        config['project_type'] = self._choose_programming_language()
        
        # Step 3: Package manager selection
        if config['project_type'] != 'generic':
            config['package_manager'] = self._choose_package_manager(config['project_type'])
        
        # Step 4: CLAUDE.md style selection
        config['claude_style'] = self._choose_claude_style()
        
        # Step 5: Template and command selection
        templates, commands = self._choose_templates_and_commands(config['project_type'])
        config['selected_templates'] = templates
        config['selected_commands'] = commands
        
        return config
    
    def _configure_existing_project(self) -> Dict[str, any]:
        """Configure an existing project."""
        config = {
            'project_status': 'existing',
            'version_control': None,
            'project_type': None,
            'package_manager': None,
            'claude_style': 'normal',
            'selected_templates': [],
            'selected_commands': []
        }
        
        # Step 1: Detect existing setup
        detected = self.detector.detect_project_type()
        vcs_info = self.detector.detect_version_control()
        
        print(f"\n🔍 Detected project type: {detected['type']} (confidence: {detected['confidence']}%)")
        if vcs_info['detected']:
            print(f"📝 Detected version control: {vcs_info['detected']}")
        if detected['package_managers']:
            print(f"📦 Detected package managers: {', '.join(detected['package_managers'])}")
        
        # Step 2: Confirm or override project type
        config['project_type'] = self._confirm_project_type(detected['type'])
        
        # Step 3: Version control (keep existing or add new)
        config['version_control'] = vcs_info['detected'] or self._choose_version_control()
        
        # Step 4: Package manager (keep existing or override)
        if detected['package_managers']:
            print(f"\n📦 Current package manager(s): {', '.join(detected['package_managers'])}")
            if self._get_yes_no("Keep existing package manager setup?", True):
                config['package_manager'] = detected['package_managers'][0]
            else:
                config['package_manager'] = self._choose_package_manager(config['project_type'])
        else:
            config['package_manager'] = self._choose_package_manager(config['project_type'])
        
        # Step 5: CLAUDE.md style selection
        config['claude_style'] = self._choose_claude_style()
        
        # Step 6: Template and command selection
        templates, commands = self._choose_templates_and_commands(config['project_type'])
        config['selected_templates'] = templates
        config['selected_commands'] = commands
        
        return config
    
    def _choose_version_control(self) -> Optional[str]:
        """Let user choose version control system."""
        if not self._get_yes_no("\n🔧 Do you want to use version control?", True):
            return None
        
        vcs_options = ['git', 'svn', 'mercurial', 'none']
        choice = self._get_user_choice(
            "Choose version control system:",
            vcs_options,
            default='git'
        )
        return choice if choice != 'none' else None
    
    def _choose_programming_language(self) -> str:
        """Let user choose programming language for empty project."""
        languages = [
            'python', 'javascript', 'typescript', 'frontend', 'rust',
            'go', 'java', 'c++', 'c#', 'php', 'ruby', 'generic'
        ]
        
        return self._get_user_choice(
            "\n💻 Choose your programming language:",
            languages,
            default='python'
        )
    
    def _confirm_project_type(self, detected_type: str) -> str:
        """Confirm or override detected project type."""
        if detected_type == 'unknown':
            print("\n❓ Could not auto-detect project type.")
            return self._choose_programming_language()
        
        if self._get_yes_no(f"\n✅ Confirmed project type: {detected_type}?", True):
            return detected_type
        else:
            return self._choose_programming_language()
    
    def _choose_package_manager(self, project_type: str) -> Optional[str]:
        """Let user choose package manager."""
        available_managers = self.detector.get_available_package_managers(project_type)
        
        if not available_managers:
            return None
        
        managers_with_none = available_managers + ['none']
        choice = self._get_user_choice(
            f"\n📦 Choose package manager for {project_type}:",
            managers_with_none,
            default=available_managers[0]
        )
        return choice if choice != 'none' else None
    
    def _choose_claude_style(self) -> str:
        """Let user choose CLAUDE.md style."""
        styles = ['normal', 'compact']
        print("\n📝 CLAUDE.md Style Options:")
        print("  • Normal: Complete documentation in single file")
        print("  • Compact: Uses @import syntax to reference external files in docs/")
        
        return self._get_user_choice(
            "Choose CLAUDE.md style:",
            styles,
            default='normal'
        )
    
    def _choose_templates_and_commands(self, project_type: str) -> Tuple[List[str], List[str]]:
        """Let user choose templates and commands."""
        print(f"\n🎯 Available templates and commands for {project_type}:")
        
        # Get available templates
        available_templates = self.template_registry.get_templates_by_type(project_type)
        available_commands = self.template_registry.get_commands_by_type(project_type)
        
        # Template selection
        selected_templates = []
        if available_templates:
            print(f"\n📄 Available CLAUDE.md templates ({len(available_templates)}):")
            for i, template_id in enumerate(available_templates[:5], 1):  # Show first 5
                template = self.template_registry.get_template(template_id)
                if template:
                    print(f"  {i}. {template.name} - {template.description[:80]}...")
            
            if self._get_yes_no("Browse and select templates?", True):
                selected_templates = self._select_multiple_items(
                    "Select templates (comma-separated numbers):",
                    available_templates,
                    lambda t: self.template_registry.get_template(t).name
                )
        
        # Command selection
        selected_commands = []
        if available_commands:
            print(f"\n⚡ Available Claude commands ({len(available_commands)}):")
            for i, cmd_id in enumerate(available_commands[:5], 1):  # Show first 5
                cmd = self.template_registry.get_template(cmd_id)
                if cmd:
                    print(f"  {i}. {cmd.name} - {cmd.description[:80]}...")
            
            if self._get_yes_no("Browse and select commands?", True):
                selected_commands = self._select_multiple_items(
                    "Select commands (comma-separated numbers):",
                    available_commands,
                    lambda c: self.template_registry.get_template(c).name
                )
        
        return selected_templates, selected_commands
    
    def _select_multiple_items(self, prompt: str, items: List[str], name_getter) -> List[str]:
        """Helper to select multiple items from a list."""
        print(f"\n{prompt}")
        print("Available options:")
        for i, item in enumerate(items, 1):
            name = name_getter(item)
            print(f"  {i}. {name}")
        
        print("\nEnter numbers separated by commas (e.g., 1,3,5) or 'all' for all:")
        
        while True:
            try:
                user_input = input("> ").strip()
                
                if user_input.lower() == 'all':
                    return items
                
                if not user_input:
                    return []
                
                indices = [int(x.strip()) - 1 for x in user_input.split(',')]
                selected = [items[i] for i in indices if 0 <= i < len(items)]
                return selected
                
            except (ValueError, IndexError):
                print("Invalid input. Please enter valid numbers or 'all'.")
    
    def _get_user_choice(self, prompt: str, choices: List[str], default: Optional[str] = None) -> str:
        """Get user choice from a list of options."""
        print(f"\n{prompt}")
        for i, choice in enumerate(choices, 1):
            marker = " (default)" if choice == default else ""
            print(f"  {i}. {choice}{marker}")
        
        while True:
            try:
                user_input = input("\nEnter your choice (number): ").strip()
                
                if not user_input and default:
                    return default
                
                choice_idx = int(user_input) - 1
                if 0 <= choice_idx < len(choices):
                    return choices[choice_idx]
                else:
                    print(f"Please enter a number between 1 and {len(choices)}")
            except (ValueError, KeyboardInterrupt):
                if user_input.lower() in ['q', 'quit', 'exit']:
                    sys.exit(0)
                print("Please enter a valid number (or 'q' to quit)")
    
    def _get_yes_no(self, prompt: str, default: bool = True) -> bool:
        """Get yes/no input from user."""
        default_str = "Y/n" if default else "y/N"
        while True:
            user_input = input(f"{prompt} [{default_str}]: ").strip().lower()
            
            if not user_input:
                return default
            
            if user_input in ['y', 'yes', 'true', '1']:
                return True
            elif user_input in ['n', 'no', 'false', '0']:
                return False
            else:
                print("Please enter 'y' or 'n'")


def format_configuration_summary(config: Dict[str, any]) -> str:
    """Format configuration summary for display."""
    summary = "\n🎯 Configuration Summary\n" + "=" * 50
    
    summary += f"\n📁 Project Status: {config['project_status']}"
    summary += f"\n💻 Project Type: {config['project_type']}"
    
    if config['version_control']:
        summary += f"\n📝 Version Control: {config['version_control']}"
    
    if config['package_manager']:
        summary += f"\n📦 Package Manager: {config['package_manager']}"
    
    summary += f"\n📄 CLAUDE.md Style: {config['claude_style']}"
    
    if config['selected_templates']:
        summary += f"\n🎨 Selected Templates: {len(config['selected_templates'])}"
    
    if config['selected_commands']:
        summary += f"\n⚡ Selected Commands: {len(config['selected_commands'])}"
    
    summary += "\n" + "=" * 50
    
    return summary