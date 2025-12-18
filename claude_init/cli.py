#!/usr/bin/env python3
"""
Command line interface for Claude Init tool.
Provides interactive configuration setup for Claude projects.
"""

import argparse
import os
import sys
from pathlib import Path
from typing import Dict, Optional

from .detector import ProjectDetector
from .generator import ConfigGenerator
from .config import ConfigManager
from .interactive_config import InteractiveConfig, format_configuration_summary
from .compact_generator import CompactClaudeGenerator


def get_user_choice(prompt: str, choices: list, default: Optional[str] = None) -> str:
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


def get_yes_no(prompt: str, default: bool = True) -> bool:
    """Get yes/no input from user."""
    default_str = "Y/n" if default else "y/N"
    while True:
        user_input = input(f"{prompt} [{default_str}]: ").strip().lower()
        
        if not user_input:
            return default
        
        if user_input in ['y', 'yes']:
            return True
        elif user_input in ['n', 'no']:
            return False
        else:
            print("Please enter 'y' for yes or 'n' for no")


def interactive_setup(target_path: Path) -> dict:
    """Run interactive setup to collect user preferences."""
    print("🎯 Claude Init - Interactive Setup")
    print("=" * 40)
    
    detector = ProjectDetector(target_path)
    project_info = detector.detect_project_type()
    
    print(f"\n📁 Project Path: {target_path}")
    print(f"🔍 Detected Project Type: {project_info['type']}")
    
    if project_info['features']:
        print(f"✨ Detected Features: {', '.join(project_info['features'])}")
    
    # Project type selection
    project_types = ["python", "javascript", "typescript", "rust", "go", "java", "generic"]
    if project_info['type'] != 'unknown':
        project_types.remove(project_info['type'])
        project_types.insert(0, project_info['type'])
    
    selected_type = get_user_choice(
        "Select project type:", 
        project_types, 
        default=project_info['type'] if project_info['type'] != 'unknown' else 'generic'
    )
    
    # Configuration options
    config = {
        'project_type': selected_type,
        'project_name': target_path.name,
        'create_claude_md': get_yes_no("Create CLAUDE.md file?", True),
        'create_vscode_settings': get_yes_no("Create VS Code settings?", True),
        'include_gitignore_rules': get_yes_no("Add Claude-specific .gitignore rules?", True),
        'setup_pre_commit': get_yes_no("Setup pre-commit hooks?", False),
        'include_examples': get_yes_no("Include example configurations?", True),
    }
    
    # Code style preferences
    if selected_type in ['python', 'javascript', 'typescript']:
        style_options = ['black', 'prettier', 'eslint', 'custom', 'none']
        if selected_type == 'python':
            style_options = ['black', 'ruff', 'flake8', 'custom', 'none']
        
        config['code_style'] = get_user_choice(
            "Select code formatting tool:",
            style_options,
            default='black' if selected_type == 'python' else 'prettier'
        )
    
    return config


def main():
    """Main CLI entry point with enhanced workflow."""
    parser = argparse.ArgumentParser(
        description="Claude Init - One-click Claude project configuration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  claude-init                    # Interactive setup in current directory
  claude-init /path/to/project   # Interactive setup in specific directory
  claude-init --type python     # Force Python project type
  claude-init --style compact   # Use compact CLAUDE.md with @import syntax
  claude-init --dry-run          # Preview changes without applying
        """
    )
    
    parser.add_argument(
        'path',
        nargs='?',
        default='.',
        help='Target directory for Claude configuration (default: current directory)'
    )
    
    parser.add_argument(
        '--type',
        choices=['python', 'javascript', 'typescript', 'frontend', 'rust', 'go', 'java', 'generic'],
        help='Force specific project type (skip detection)'
    )
    
    parser.add_argument(
        '--style',
        choices=['normal', 'compact'],
        help='CLAUDE.md style: normal (single file) or compact (@import syntax)'
    )
    
    parser.add_argument(
        '--package-manager',
        help='Force specific package manager (e.g., uv, poetry, npm, yarn)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Preview changes without applying them'
    )
    
    parser.add_argument(
        '--non-interactive',
        action='store_true',
        help='Use default settings without prompting'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version=f'Claude Init {__import__("claude_init").__version__}'
    )
    
    args = parser.parse_args()
    
    # Resolve target path
    target_path = Path(args.path).resolve()
    
    # Create directory if it doesn't exist
    if not target_path.exists():
        try:
            target_path.mkdir(parents=True, exist_ok=True)
            print(f"📁 Created directory: {target_path}")
        except PermissionError:
            print(f"❌ Error: Permission denied creating directory '{target_path}'")
            sys.exit(1)
        except Exception as e:
            print(f"❌ Error: Could not create directory '{target_path}': {e}")
            sys.exit(1)
    
    if not target_path.is_dir():
        print(f"❌ Error: Path '{target_path}' is not a directory")
        sys.exit(1)
    
    try:
        if args.non_interactive:
            # Use default configuration with CLI overrides
            detector = ProjectDetector(target_path)
            project_info = detector.detect_project_type()
            vcs_info = detector.detect_version_control()
            
            config = {
                'project_status': 'empty' if detector.is_empty_project() else 'existing',
                'project_type': args.type or project_info['type'] or 'generic',
                'package_manager': args.package_manager or (project_info['package_managers'][0] if project_info['package_managers'] else None),
                'version_control': vcs_info['detected'] or 'git',
                'claude_style': args.style or 'normal',
                'selected_templates': [],
                'selected_commands': []
            }
        else:
            # Enhanced interactive setup
            interactive_config = InteractiveConfig(target_path)
            config = interactive_config.run_configuration_wizard()
            
            # Apply CLI overrides
            if args.type:
                config['project_type'] = args.type
            if args.package_manager:
                config['package_manager'] = args.package_manager
            if args.style:
                config['claude_style'] = args.style
        
        # Display configuration summary
        print(format_configuration_summary(config))
        
        if not args.non_interactive and not args.dry_run:
            if not get_yes_no("\n🚀 Proceed with this configuration?", True):
                print("👋 Setup cancelled by user")
                sys.exit(0)
        
        # Generate configuration files
        if args.dry_run:
            print("\n🔍 Dry Run - Preview of changes:")
            _preview_changes(target_path, config)
        else:
            print("\n⚙️  Generating Claude configuration...")
            _generate_project_configuration(target_path, config)
            print("\n✅ Claude configuration completed successfully!")
            print(f"📁 Configuration created in: {target_path}")
            
    except KeyboardInterrupt:
        print("\n\n👋 Setup cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


def _preview_changes(target_path: Path, config: Dict[str, any]) -> None:
    """Preview what changes would be made."""
    print("📋 Files that would be created/modified:")
    
    # CLAUDE.md
    if config['claude_style'] == 'compact':
        print("  • CLAUDE.md (compact with @import references)")
        print("  • docs/claude/ (directory structure with imported files)")
    else:
        print("  • CLAUDE.md (complete documentation)")
    
    # Version control
    if config['version_control'] and not (target_path / '.git').exists():
        print(f"  • .git/ (initialize {config['version_control']} repository)")
    
    # Project type specific files
    project_type = config['project_type']
    if project_type == 'python' and config['package_manager']:
        if config['package_manager'] == 'uv':
            print("  • pyproject.toml (uv configuration)")
            print("  • .python-version (Python version pinning)")
        elif config['package_manager'] == 'poetry':
            print("  • pyproject.toml (Poetry configuration)")
    
    # Selected templates and commands
    if config['selected_templates']:
        print(f"  • {len(config['selected_templates'])} template files")
    if config['selected_commands']:
        print(f"  • .claude/commands/ ({len(config['selected_commands'])} command files)")
    
    print("  • .vscode/settings.json (VS Code configuration)")
    print("  • .gitignore (Claude-specific rules)")


def _generate_project_configuration(target_path: Path, config: Dict[str, any]) -> None:
    """Generate the complete project configuration."""
    
    # Step 1: Initialize version control if needed
    if config['version_control'] and not (target_path / '.git').exists():
        import subprocess
        try:
            subprocess.run(['git', 'init'], cwd=target_path, check=True, capture_output=True)
            print(f"  ✓ Initialized {config['version_control']} repository")
        except subprocess.CalledProcessError:
            print(f"  ⚠️  Could not initialize {config['version_control']} repository")
    
    # Step 2: Generate CLAUDE.md based on style
    if config['claude_style'] == 'compact':
        compact_gen = CompactClaudeGenerator(target_path)
        
        # Create docs structure
        compact_gen.ensure_docs_directory_exists()
        docs_files = compact_gen.create_docs_structure(config)
        
        # Write all docs files
        for filename, content in docs_files.items():
            file_path = compact_gen.docs_dir / filename
            file_path.write_text(content, encoding='utf-8')
        
        # Generate compact CLAUDE.md
        claude_content = compact_gen.generate_compact_claude_md(config)
        (target_path / 'CLAUDE.md').write_text(claude_content, encoding='utf-8')
        print(f"  ✓ Created compact CLAUDE.md with {len(docs_files)} imported files")
        
    else:
        # Use existing generator for normal mode - convert config format
        legacy_config = {
            'project_type': config.get('project_type', 'generic'),
            'project_name': target_path.name,
            'create_claude_md': True,
            'create_vscode_settings': True,
            'include_gitignore_rules': True,
            'setup_pre_commit': False,
            'include_examples': True,
            'code_style': 'black' if config.get('project_type') == 'python' else 'prettier'
        }
        generator = ConfigGenerator(target_path, legacy_config)
        generator.generate_all()
        print("  ✓ Created standard CLAUDE.md and configuration")
    
    # Step 3: Copy selected templates and commands
    if config['selected_templates'] or config['selected_commands']:
        from .templates.template_registry import TemplateRegistry
        registry = TemplateRegistry(Path(__file__).parent / "templates")
        
        # Copy selected templates
        for template_id in config['selected_templates']:
            template = registry.get_template(template_id)
            if template:
                # Copy template to appropriate location based on style
                if config['claude_style'] == 'compact':
                    dest_dir = target_path / "docs" / "claude" / "templates"
                    dest_dir.mkdir(parents=True, exist_ok=True)
                    dest_file = dest_dir / f"{template_id}.md"
                else:
                    dest_file = target_path / f"{template.name.lower().replace(' ', '-')}.md"
                
                # Read template content and copy
                template_file = registry.templates_dir / template.category / f"{template_id}.md"
                if template_file.exists():
                    dest_file.write_text(template_file.read_text(encoding='utf-8'), encoding='utf-8')
        
        # Copy selected commands
        commands_dir = target_path / ".claude" / "commands"
        commands_dir.mkdir(parents=True, exist_ok=True)
        
        # Create mapping from template ID to actual filename and location
        command_file_mapping = {
            'add_to_changelog_berrydev': ('commands', 'add-to-changelog.md'),
            'reflection_optimization_acm': ('commands', 'reflection.md'),
            'analyze_codebase_kingler': ('commands', 'analyze_codebase.md'),
            'todo_manager_chrisleyva': ('commands', 'todo-manager.md'),
            # Note: add_template_command_claudeinit is excluded from user selection
        }
        
        for command_id in config['selected_commands']:
            command = registry.get_template(command_id)
            if command:
                # Use mapping to find correct directory and filename
                if command_id in command_file_mapping:
                    subdir, filename = command_file_mapping[command_id]
                    if subdir.startswith('.claude'):
                        # Special case for files in project root .claude directory
                        command_file = Path(__file__).parent.parent / subdir / filename
                    else:
                        command_file = registry.templates_dir / subdir / filename
                else:
                    # Fallback to default
                    command_file = registry.templates_dir / "commands" / f"{command_id}.md"
                    filename = f"{command_id}.md"
                
                if command_file.exists():
                    dest_file = commands_dir / filename
                    dest_file.write_text(command_file.read_text(encoding='utf-8'), encoding='utf-8')
                else:
                    print(f"  ⚠️  Command file not found: {command_file}")
                    print(f"     Looking for: {filename}")
        
        print(f"  ✓ Copied {len(config['selected_templates'])} templates and {len(config['selected_commands'])} commands")
    
    # Step 4: Initialize package manager if needed
    if config['package_manager'] and config['project_status'] == 'empty':
        _initialize_package_manager(target_path, config['package_manager'], config['project_type'])


def _initialize_package_manager(target_path: Path, package_manager: str, project_type: str) -> None:
    """Initialize package manager for empty projects."""
    import subprocess
    
    try:
        if package_manager == 'uv' and project_type == 'python':
            subprocess.run(['uv', 'init', '--no-readme'], cwd=target_path, check=True, capture_output=True)
            print(f"  ✓ Initialized uv project")
        elif package_manager == 'poetry' and project_type == 'python':
            subprocess.run(['poetry', 'init', '--no-interaction'], cwd=target_path, check=True, capture_output=True)
            print(f"  ✓ Initialized Poetry project")
        elif package_manager == 'npm' and project_type in ['javascript', 'typescript']:
            subprocess.run(['npm', 'init', '-y'], cwd=target_path, check=True, capture_output=True)
            print(f"  ✓ Initialized npm project")
    except subprocess.CalledProcessError:
        print(f"  ⚠️  Could not initialize {package_manager} (not installed or failed)")
    except FileNotFoundError:
        print(f"  ⚠️  {package_manager} not found on system")


if __name__ == '__main__':
    main()