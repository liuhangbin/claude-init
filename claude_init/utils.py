"""
Utility functions for Claude Init.
Common helper functions used across the application.
"""

import os
import sys
import subprocess
from pathlib import Path
from typing import List, Optional, Dict, Any


def is_git_repo(path: Path) -> bool:
    """Check if the given path is a git repository."""
    return (path / '.git').exists()


def get_git_root(path: Path) -> Optional[Path]:
    """Get the root directory of the git repository."""
    current = path.resolve()
    
    while current != current.parent:
        if (current / '.git').exists():
            return current
        current = current.parent
    
    return None


def run_command(command: List[str], cwd: Optional[Path] = None, capture_output: bool = True) -> subprocess.CompletedProcess:
    """
    Run a shell command and return the result.
    
    Args:
        command: List of command parts
        cwd: Working directory to run command in
        capture_output: Whether to capture stdout/stderr
    
    Returns:
        CompletedProcess object with result
    """
    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            capture_output=capture_output,
            text=True,
            check=False
        )
        return result
    except FileNotFoundError:
        # Command not found
        return subprocess.CompletedProcess(
            command, 1, stdout="", stderr=f"Command '{command[0]}' not found"
        )


def check_command_available(command: str) -> bool:
    """Check if a command is available in the system PATH."""
    try:
        result = subprocess.run(
            ['which', command] if os.name != 'nt' else ['where', command],
            capture_output=True,
            check=False
        )
        return result.returncode == 0
    except FileNotFoundError:
        return False


def detect_package_manager(project_path: Path) -> Optional[str]:
    """
    Detect the package manager used in a JavaScript/TypeScript project.
    
    Returns:
        Package manager name or None if not detected
    """
    if (project_path / 'yarn.lock').exists():
        return 'yarn'
    elif (project_path / 'pnpm-lock.yaml').exists():
        return 'pnpm'
    elif (project_path / 'package-lock.json').exists():
        return 'npm'
    elif (project_path / 'package.json').exists():
        return 'npm'  # Default for package.json without lock file
    
    return None


def get_python_version(project_path: Path) -> Optional[str]:
    """
    Get the Python version requirement from project files.
    
    Returns:
        Version string or None if not found
    """
    # Check .python-version file
    python_version_file = project_path / '.python-version'
    if python_version_file.exists():
        return python_version_file.read_text().strip()
    
    # Check runtime.txt (Heroku style)
    runtime_file = project_path / 'runtime.txt'
    if runtime_file.exists():
        content = runtime_file.read_text().strip()
        if content.startswith('python-'):
            return content[7:]  # Remove 'python-' prefix
    
    # Check pyproject.toml
    pyproject_file = project_path / 'pyproject.toml'
    if pyproject_file.exists():
        try:
            import tomllib
            with open(pyproject_file, 'rb') as f:
                data = tomllib.load(f)
            
            # Check project.requires-python
            if 'project' in data and 'requires-python' in data['project']:
                return data['project']['requires-python']
                
        except (ImportError, FileNotFoundError, KeyError):
            pass
    
    return None


def get_node_version(project_path: Path) -> Optional[str]:
    """
    Get the Node.js version requirement from project files.
    
    Returns:
        Version string or None if not found
    """
    # Check .nvmrc file
    nvmrc_file = project_path / '.nvmrc'
    if nvmrc_file.exists():
        return nvmrc_file.read_text().strip()
    
    # Check .node-version file
    node_version_file = project_path / '.node-version'
    if node_version_file.exists():
        return node_version_file.read_text().strip()
    
    # Check package.json engines field
    package_json_file = project_path / 'package.json'
    if package_json_file.exists():
        try:
            import json
            with open(package_json_file) as f:
                data = json.load(f)
            
            if 'engines' in data and 'node' in data['engines']:
                return data['engines']['node']
                
        except (json.JSONDecodeError, FileNotFoundError, KeyError):
            pass
    
    return None


def validate_project_name(name: str) -> bool:
    """
    Validate project name for various constraints.
    
    Args:
        name: Project name to validate
    
    Returns:
        True if valid, False otherwise
    """
    if not name:
        return False
    
    # Check length
    if len(name) < 1 or len(name) > 214:
        return False
    
    # Check for invalid characters (basic validation)
    invalid_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|']
    if any(char in name for char in invalid_chars):
        return False
    
    # Check if it starts/ends with dots or spaces
    if name.startswith('.') or name.endswith('.'):
        return False
    
    if name.startswith(' ') or name.endswith(' '):
        return False
    
    return True


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
    
    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    import math
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)
    return f"{s} {size_names[i]}"


def create_backup(file_path: Path) -> Optional[Path]:
    """
    Create a backup of an existing file.
    
    Args:
        file_path: Path to the file to backup
    
    Returns:
        Path to backup file or None if failed
    """
    if not file_path.exists():
        return None
    
    backup_path = file_path.with_suffix(file_path.suffix + '.backup')
    counter = 1
    
    # Find available backup name
    while backup_path.exists():
        backup_path = file_path.with_suffix(f'{file_path.suffix}.backup.{counter}')
        counter += 1
    
    try:
        import shutil
        shutil.copy2(file_path, backup_path)
        return backup_path
    except (OSError, IOError):
        return None


def get_editor_config(project_path: Path) -> Dict[str, Any]:
    """
    Read .editorconfig file if it exists.
    
    Args:
        project_path: Project directory path
    
    Returns:
        Dictionary with editor configuration
    """
    editorconfig_path = project_path / '.editorconfig'
    config = {}
    
    if editorconfig_path.exists():
        try:
            import configparser
            parser = configparser.ConfigParser()
            parser.read(editorconfig_path)
            
            for section in parser.sections():
                config[section] = dict(parser.items(section))
                
        except (configparser.Error, FileNotFoundError):
            pass
    
    return config


def safe_write_file(file_path: Path, content: str, create_backup: bool = True) -> bool:
    """
    Safely write content to a file with optional backup.
    
    Args:
        file_path: Path to write to
        content: Content to write
        create_backup: Whether to create backup of existing file
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Create backup if file exists and backup is requested
        if file_path.exists() and create_backup:
            backup_path = create_backup(file_path)
            if backup_path:
                print(f"📋 Created backup: {backup_path.name}")
        
        # Ensure parent directory exists
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write content
        file_path.write_text(content, encoding='utf-8')
        return True
        
    except (OSError, IOError) as e:
        print(f"❌ Error writing {file_path}: {e}")
        return False


def get_terminal_width() -> int:
    """
    Get terminal width for formatting output.
    
    Returns:
        Terminal width in characters
    """
    try:
        import shutil
        return shutil.get_terminal_size().columns
    except (AttributeError, OSError):
        return 80  # Default width


def print_separator(char: str = "=", width: Optional[int] = None) -> None:
    """
    Print a separator line.
    
    Args:
        char: Character to use for separator
        width: Width of separator (uses terminal width if None)
    """
    if width is None:
        width = get_terminal_width()
    
    print(char * width)


def confirm_action(message: str, default: bool = False) -> bool:
    """
    Ask user for confirmation.
    
    Args:
        message: Confirmation message
        default: Default value if user just presses Enter
    
    Returns:
        True if confirmed, False otherwise
    """
    default_str = " [Y/n]" if default else " [y/N]"
    
    while True:
        try:
            response = input(f"{message}{default_str}: ").strip().lower()
            
            if not response:
                return default
            
            if response in ['y', 'yes']:
                return True
            elif response in ['n', 'no']:
                return False
            else:
                print("Please enter 'y' for yes or 'n' for no")
                
        except (KeyboardInterrupt, EOFError):
            return False