"""
Tests for utility functions.
"""

import tempfile
import json
from pathlib import Path
import pytest

from claude_init.utils import (
    is_git_repo, get_git_root, detect_package_manager,
    get_python_version, get_node_version, validate_project_name,
    format_file_size, create_backup, safe_write_file
)


@pytest.fixture
def temp_project_dir():
    """Create a temporary directory for testing."""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield Path(temp_dir)


class TestUtilityFunctions:
    """Test cases for utility functions."""
    
    def test_is_git_repo_true(self, temp_project_dir):
        """Test git repository detection when .git exists."""
        (temp_project_dir / '.git').mkdir()
        assert is_git_repo(temp_project_dir) is True
    
    def test_is_git_repo_false(self, temp_project_dir):
        """Test git repository detection when .git doesn't exist."""
        assert is_git_repo(temp_project_dir) is False
    
    def test_get_git_root_found(self, temp_project_dir):
        """Test git root detection when repository exists."""
        (temp_project_dir / '.git').mkdir()
        subdir = temp_project_dir / 'subdir'
        subdir.mkdir()
        
        assert get_git_root(subdir) == temp_project_dir
    
    def test_get_git_root_not_found(self, temp_project_dir):
        """Test git root detection when no repository exists."""
        assert get_git_root(temp_project_dir) is None
    
    def test_detect_package_manager_yarn(self, temp_project_dir):
        """Test package manager detection for Yarn."""
        (temp_project_dir / 'yarn.lock').touch()
        assert detect_package_manager(temp_project_dir) == 'yarn'
    
    def test_detect_package_manager_npm(self, temp_project_dir):
        """Test package manager detection for npm."""
        (temp_project_dir / 'package-lock.json').touch()
        assert detect_package_manager(temp_project_dir) == 'npm'
    
    def test_detect_package_manager_pnpm(self, temp_project_dir):
        """Test package manager detection for pnpm."""
        (temp_project_dir / 'pnpm-lock.yaml').touch()
        assert detect_package_manager(temp_project_dir) == 'pnpm'
    
    def test_detect_package_manager_package_json_only(self, temp_project_dir):
        """Test package manager detection with only package.json."""
        (temp_project_dir / 'package.json').write_text('{"name": "test"}')
        assert detect_package_manager(temp_project_dir) == 'npm'
    
    def test_detect_package_manager_none(self, temp_project_dir):
        """Test package manager detection when none found."""
        assert detect_package_manager(temp_project_dir) is None
    
    def test_get_python_version_python_version_file(self, temp_project_dir):
        """Test Python version detection from .python-version file."""
        (temp_project_dir / '.python-version').write_text('3.9.0')
        assert get_python_version(temp_project_dir) == '3.9.0'
    
    def test_get_python_version_runtime_txt(self, temp_project_dir):
        """Test Python version detection from runtime.txt file."""
        (temp_project_dir / 'runtime.txt').write_text('python-3.8.10')
        assert get_python_version(temp_project_dir) == '3.8.10'
    
    def test_get_python_version_none(self, temp_project_dir):
        """Test Python version detection when no version found."""
        assert get_python_version(temp_project_dir) is None
    
    def test_get_node_version_nvmrc(self, temp_project_dir):
        """Test Node.js version detection from .nvmrc file."""
        (temp_project_dir / '.nvmrc').write_text('18.16.0')
        assert get_node_version(temp_project_dir) == '18.16.0'
    
    def test_get_node_version_node_version_file(self, temp_project_dir):
        """Test Node.js version detection from .node-version file."""
        (temp_project_dir / '.node-version').write_text('16.20.0')
        assert get_node_version(temp_project_dir) == '16.20.0'
    
    def test_get_node_version_package_json(self, temp_project_dir):
        """Test Node.js version detection from package.json engines."""
        package_json = {
            "name": "test",
            "engines": {
                "node": ">=18.0.0"
            }
        }
        (temp_project_dir / 'package.json').write_text(json.dumps(package_json))
        assert get_node_version(temp_project_dir) == '>=18.0.0'
    
    def test_get_node_version_none(self, temp_project_dir):
        """Test Node.js version detection when no version found."""
        assert get_node_version(temp_project_dir) is None
    
    def test_validate_project_name_valid(self):
        """Test project name validation with valid names."""
        assert validate_project_name('my-project') is True
        assert validate_project_name('my_project') is True
        assert validate_project_name('MyProject') is True
        assert validate_project_name('project123') is True
    
    def test_validate_project_name_invalid(self):
        """Test project name validation with invalid names."""
        assert validate_project_name('') is False
        assert validate_project_name('my/project') is False
        assert validate_project_name('my\\project') is False
        assert validate_project_name('.project') is False
        assert validate_project_name('project.') is False
        assert validate_project_name(' project') is False
        assert validate_project_name('project ') is False
        assert validate_project_name('a' * 215) is False  # Too long
    
    def test_format_file_size(self):
        """Test file size formatting."""
        assert format_file_size(0) == "0 B"
        assert format_file_size(1024) == "1.0 KB"
        assert format_file_size(1024 * 1024) == "1.0 MB"
        assert format_file_size(1536) == "1.5 KB"
        assert format_file_size(1024 * 1024 * 1024) == "1.0 GB"
    
    def test_create_backup(self, temp_project_dir):
        """Test backup file creation."""
        original_file = temp_project_dir / 'test.txt'
        original_file.write_text('original content')
        
        backup_path = create_backup(original_file)
        
        assert backup_path is not None
        assert backup_path.exists()
        assert backup_path.read_text() == 'original content'
        assert backup_path.name == 'test.txt.backup'
    
    def test_create_backup_multiple(self, temp_project_dir):
        """Test backup file creation with multiple backups."""
        original_file = temp_project_dir / 'test.txt'
        original_file.write_text('original content')
        
        # Create first backup
        backup1 = create_backup(original_file)
        assert backup1.name == 'test.txt.backup'
        
        # Create second backup
        backup2 = create_backup(original_file)
        assert backup2.name == 'test.txt.backup.1'
        
        # Create third backup
        backup3 = create_backup(original_file)
        assert backup3.name == 'test.txt.backup.2'
    
    def test_create_backup_nonexistent_file(self, temp_project_dir):
        """Test backup creation for non-existent file."""
        nonexistent_file = temp_project_dir / 'nonexistent.txt'
        backup_path = create_backup(nonexistent_file)
        assert backup_path is None
    
    def test_safe_write_file_new(self, temp_project_dir):
        """Test safe file writing for new file."""
        test_file = temp_project_dir / 'test.txt'
        content = 'Hello, World!'
        
        result = safe_write_file(test_file, content)
        
        assert result is True
        assert test_file.exists()
        assert test_file.read_text() == content
    
    def test_safe_write_file_with_backup(self, temp_project_dir):
        """Test safe file writing with backup creation."""
        test_file = temp_project_dir / 'test.txt'
        test_file.write_text('original content')
        
        new_content = 'new content'
        result = safe_write_file(test_file, new_content, create_backup=True)
        
        assert result is True
        assert test_file.read_text() == new_content
        
        backup_file = temp_project_dir / 'test.txt.backup'
        assert backup_file.exists()
        assert backup_file.read_text() == 'original content'
    
    def test_safe_write_file_no_backup(self, temp_project_dir):
        """Test safe file writing without backup creation."""
        test_file = temp_project_dir / 'test.txt'
        test_file.write_text('original content')
        
        new_content = 'new content'
        result = safe_write_file(test_file, new_content, create_backup=False)
        
        assert result is True
        assert test_file.read_text() == new_content
        
        backup_file = temp_project_dir / 'test.txt.backup'
        assert not backup_file.exists()
    
    def test_safe_write_file_create_directories(self, temp_project_dir):
        """Test safe file writing with directory creation."""
        nested_file = temp_project_dir / 'nested' / 'dir' / 'test.txt'
        content = 'nested content'
        
        result = safe_write_file(nested_file, content)
        
        assert result is True
        assert nested_file.exists()
        assert nested_file.read_text() == content
        assert nested_file.parent.exists()
    
    def test_get_terminal_width(self):
        """Test terminal width detection."""
        width = __import__('claude_init.utils', fromlist=['get_terminal_width']).get_terminal_width()
        assert isinstance(width, int)
        assert width > 0
    
    @pytest.mark.parametrize("char,expected_len", [
        ("=", 40),
        ("-", 20),
        ("*", 60),
    ])
    def test_print_separator(self, char, expected_len, capsys):
        """Test separator printing."""
        __import__('claude_init.utils', fromlist=['print_separator']).print_separator(char, expected_len)
        captured = capsys.readouterr()
        assert len(captured.out.strip()) == expected_len
        assert all(c == char for c in captured.out.strip())