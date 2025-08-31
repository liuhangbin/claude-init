"""
Tests for configuration generator functionality.
"""

import tempfile
import json
from pathlib import Path
import pytest

from claude_init.generator import ConfigGenerator


@pytest.fixture
def temp_project_dir():
    """Create a temporary directory for testing."""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield Path(temp_dir)


@pytest.fixture
def sample_config():
    """Sample configuration for testing."""
    return {
        'project_type': 'python',
        'project_name': 'test-project',
        'create_claude_md': True,
        'create_vscode_settings': True,
        'include_gitignore_rules': True,
        'setup_pre_commit': False,
        'include_examples': True,
        'code_style': 'black'
    }


class TestConfigGenerator:
    """Test cases for ConfigGenerator class."""
    
    def test_generate_claude_md(self, temp_project_dir, sample_config):
        """Test CLAUDE.md generation."""
        generator = ConfigGenerator(temp_project_dir, sample_config)
        generator._generate_claude_md()
        
        claude_md_path = temp_project_dir / 'CLAUDE.md'
        assert claude_md_path.exists()
        
        content = claude_md_path.read_text()
        assert 'test-project' in content
        assert 'Python' in content
        assert 'Project Overview' in content
        assert 'Development Commands' in content
    
    def test_generate_vscode_settings(self, temp_project_dir, sample_config):
        """Test VS Code settings generation."""
        generator = ConfigGenerator(temp_project_dir, sample_config)
        generator._generate_vscode_settings()
        
        vscode_dir = temp_project_dir / '.vscode'
        assert vscode_dir.exists()
        
        settings_file = vscode_dir / 'settings.json'
        assert settings_file.exists()
        
        with open(settings_file) as f:
            settings = json.load(f)
        
        assert settings['files.trimTrailingWhitespace'] is True
        assert settings['editor.formatOnSave'] is True
        assert 'python.defaultInterpreterPath' in settings
    
    def test_generate_vscode_tasks(self, temp_project_dir, sample_config):
        """Test VS Code tasks generation."""
        generator = ConfigGenerator(temp_project_dir, sample_config)
        generator._generate_vscode_settings()
        
        tasks_file = temp_project_dir / '.vscode' / 'tasks.json'
        assert tasks_file.exists()
        
        with open(tasks_file) as f:
            tasks = json.load(f)
        
        assert tasks['version'] == '2.0.0'
        assert 'tasks' in tasks
        assert len(tasks['tasks']) > 0
        
        # Check if we have expected tasks
        task_labels = [task['label'] for task in tasks['tasks']]
        assert 'Run Tests' in task_labels
    
    def test_update_gitignore_new_file(self, temp_project_dir, sample_config):
        """Test gitignore creation when file doesn't exist."""
        generator = ConfigGenerator(temp_project_dir, sample_config)
        generator._update_gitignore()
        
        gitignore_path = temp_project_dir / '.gitignore'
        assert gitignore_path.exists()
        
        content = gitignore_path.read_text()
        assert '# Claude-specific files' in content
        assert '.claude/' in content
        assert '__pycache__/' in content  # Python-specific
    
    def test_update_gitignore_existing_file(self, temp_project_dir, sample_config):
        """Test gitignore update when file already exists."""
        gitignore_path = temp_project_dir / '.gitignore'
        gitignore_path.write_text('# Existing content\n*.log\n')
        
        generator = ConfigGenerator(temp_project_dir, sample_config)
        generator._update_gitignore()
        
        content = gitignore_path.read_text()
        assert '# Existing content' in content
        assert '*.log' in content
        assert '# Claude-specific files' in content
        assert '.claude/' in content
    
    def test_generate_code_style_config_black(self, temp_project_dir, sample_config):
        """Test Black code style configuration generation."""
        generator = ConfigGenerator(temp_project_dir, sample_config)
        generator._generate_code_style_config()
        
        pyproject_path = temp_project_dir / 'pyproject.toml'
        assert pyproject_path.exists()
        
        content = pyproject_path.read_text()
        assert '[tool.black]' in content
        assert 'line-length = 88' in content
    
    def test_generate_code_style_config_prettier(self, temp_project_dir):
        """Test Prettier code style configuration generation."""
        config = {
            'project_type': 'javascript',
            'project_name': 'test-project',
            'code_style': 'prettier'
        }
        
        generator = ConfigGenerator(temp_project_dir, config)
        generator._generate_code_style_config()
        
        prettier_path = temp_project_dir / '.prettierrc'
        assert prettier_path.exists()
        
        with open(prettier_path) as f:
            prettier_config = json.load(f)
        
        assert prettier_config['semi'] is True
        assert prettier_config['printWidth'] == 80
    
    def test_generate_all_files(self, temp_project_dir, sample_config):
        """Test generation of all configuration files."""
        generator = ConfigGenerator(temp_project_dir, sample_config)
        generated_files = generator.generate_all()
        
        assert len(generated_files) > 0
        assert 'CLAUDE.md' in generated_files
        assert '.vscode/settings.json' in generated_files
        
        # Verify files actually exist
        assert (temp_project_dir / 'CLAUDE.md').exists()
        assert (temp_project_dir / '.vscode' / 'settings.json').exists()
        assert (temp_project_dir / '.gitignore').exists()
    
    def test_preview_changes(self, temp_project_dir, sample_config, capsys):
        """Test preview functionality."""
        generator = ConfigGenerator(temp_project_dir, sample_config)
        generator.preview_changes()
        
        captured = capsys.readouterr()
        assert 'CLAUDE.md' in captured.out
        assert '.vscode/settings.json' in captured.out
        assert '.gitignore' in captured.out
    
    def test_template_variables_python(self, temp_project_dir, sample_config):
        """Test template variable generation for Python projects."""
        generator = ConfigGenerator(temp_project_dir, sample_config)
        variables = generator._get_template_variables()
        
        assert variables['test_command'] == 'pytest'
        assert variables['build_command'] == 'pip install -e .'
        assert variables['lint_command'] == 'flake8 .'
        assert variables['format_command'] == 'black .'
    
    def test_template_variables_javascript(self, temp_project_dir):
        """Test template variable generation for JavaScript projects."""
        config = {
            'project_type': 'javascript',
            'project_name': 'test-project'
        }
        
        generator = ConfigGenerator(temp_project_dir, config)
        variables = generator._get_template_variables()
        
        assert variables['test_command'] == 'npm test'
        assert variables['build_command'] == 'npm run build'
        assert variables['lint_command'] == 'npm run lint'
        assert variables['format_command'] == 'npm run format'
    
    def test_template_variables_rust(self, temp_project_dir):
        """Test template variable generation for Rust projects."""
        config = {
            'project_type': 'rust',
            'project_name': 'test-project'
        }
        
        generator = ConfigGenerator(temp_project_dir, config)
        variables = generator._get_template_variables()
        
        assert variables['test_command'] == 'cargo test'
        assert variables['build_command'] == 'cargo build'
        assert variables['lint_command'] == 'cargo clippy'
        assert variables['format_command'] == 'cargo fmt'
    
    def test_get_style_config_files(self, temp_project_dir, sample_config):
        """Test getting list of style config files."""
        generator = ConfigGenerator(temp_project_dir, sample_config)
        files = generator._get_style_config_files()
        
        assert 'pyproject.toml' in files
    
    def test_different_project_types(self, temp_project_dir):
        """Test configuration generation for different project types."""
        project_types = ['python', 'javascript', 'typescript', 'rust', 'go', 'java']
        
        for project_type in project_types:
            config = {
                'project_type': project_type,
                'project_name': f'test-{project_type}',
                'create_claude_md': True,
                'create_vscode_settings': True,
                'include_gitignore_rules': False,  # Skip to avoid conflicts
                'setup_pre_commit': False,
                'code_style': 'none'
            }
            
            # Clean up from previous iteration
            for file in temp_project_dir.iterdir():
                if file.is_file():
                    file.unlink()
                elif file.is_dir():
                    import shutil
                    shutil.rmtree(file)
            
            generator = ConfigGenerator(temp_project_dir, config)
            generated_files = generator.generate_all()
            
            assert len(generated_files) >= 2  # At least CLAUDE.md and settings
            assert (temp_project_dir / 'CLAUDE.md').exists()
            
            # Verify project type is in CLAUDE.md
            content = (temp_project_dir / 'CLAUDE.md').read_text()
            assert project_type.title() in content