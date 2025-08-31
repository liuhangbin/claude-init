"""
Tests for project detection functionality.
"""

import tempfile
import pytest
from pathlib import Path

from claude_init.detector import ProjectDetector


@pytest.fixture
def temp_project_dir():
    """Create a temporary directory for testing."""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield Path(temp_dir)


class TestProjectDetector:
    """Test cases for ProjectDetector class."""
    
    def test_detect_python_project(self, temp_project_dir):
        """Test detection of Python projects."""
        # Create Python project files
        (temp_project_dir / "requirements.txt").touch()
        (temp_project_dir / "main.py").touch()
        
        detector = ProjectDetector(temp_project_dir)
        result = detector.detect_project_type()
        
        assert result['type'] == 'python'
        assert result['confidence'] > 50
        assert 'pip requirements' in result['features']
    
    def test_detect_javascript_project(self, temp_project_dir):
        """Test detection of JavaScript projects."""
        # Create JavaScript project files
        (temp_project_dir / "package.json").write_text('{"name": "test"}')
        (temp_project_dir / "index.js").touch()
        
        detector = ProjectDetector(temp_project_dir)
        result = detector.detect_project_type()
        
        assert result['type'] == 'javascript'
        assert result['confidence'] > 50
        assert 'npm package' in result['features']
    
    def test_detect_typescript_project(self, temp_project_dir):
        """Test detection of TypeScript projects."""
        # Create TypeScript project files
        (temp_project_dir / "tsconfig.json").write_text('{}')
        (temp_project_dir / "index.ts").touch()
        (temp_project_dir / "package.json").write_text('{"name": "test"}')
        
        detector = ProjectDetector(temp_project_dir)
        result = detector.detect_project_type()
        
        assert result['type'] == 'typescript'
        assert result['confidence'] > 70
        assert 'typescript config' in result['features']
    
    def test_detect_rust_project(self, temp_project_dir):
        """Test detection of Rust projects."""
        # Create Rust project files
        (temp_project_dir / "Cargo.toml").write_text('[package]\nname = "test"')
        (temp_project_dir / "src").mkdir()
        (temp_project_dir / "src" / "main.rs").touch()
        
        detector = ProjectDetector(temp_project_dir)
        result = detector.detect_project_type()
        
        assert result['type'] == 'rust'
        assert result['confidence'] > 80
        assert 'cargo project' in result['features']
    
    def test_detect_go_project(self, temp_project_dir):
        """Test detection of Go projects."""
        # Create Go project files
        (temp_project_dir / "go.mod").write_text('module test')
        (temp_project_dir / "main.go").touch()
        
        detector = ProjectDetector(temp_project_dir)
        result = detector.detect_project_type()
        
        assert result['type'] == 'go'
        assert result['confidence'] > 80
        assert 'go modules' in result['features']
    
    def test_detect_java_maven_project(self, temp_project_dir):
        """Test detection of Java Maven projects."""
        # Create Java Maven project files
        (temp_project_dir / "pom.xml").write_text('<project></project>')
        src_dir = temp_project_dir / "src" / "main" / "java"
        src_dir.mkdir(parents=True)
        (src_dir / "Main.java").touch()
        
        detector = ProjectDetector(temp_project_dir)
        result = detector.detect_project_type()
        
        assert result['type'] == 'java'
        assert result['confidence'] > 50
        assert 'maven project' in result['features']
    
    def test_detect_unknown_project(self, temp_project_dir):
        """Test detection when no specific project type is found."""
        # Create only generic files
        (temp_project_dir / "README.md").touch()
        (temp_project_dir / "data.txt").touch()
        
        detector = ProjectDetector(temp_project_dir)
        result = detector.detect_project_type()
        
        assert result['type'] == 'unknown'
        assert result['confidence'] == 0
    
    def test_has_file_detection(self, temp_project_dir):
        """Test file detection methods."""
        (temp_project_dir / "test.py").touch()
        (temp_project_dir / "config.json").touch()
        
        detector = ProjectDetector(temp_project_dir)
        
        assert detector._has_file("test.py")
        assert detector._has_file("config.json")
        assert not detector._has_file("nonexistent.py")
    
    def test_has_extension_detection(self, temp_project_dir):
        """Test extension detection methods."""
        (temp_project_dir / "script.py").touch()
        (temp_project_dir / "app.js").touch()
        (temp_project_dir / "component.tsx").touch()
        
        detector = ProjectDetector(temp_project_dir)
        
        assert detector._has_extension(".py")
        assert detector._has_extension(".js")
        assert detector._has_extension(".tsx")
        assert not detector._has_extension(".go")
    
    def test_has_directory_detection(self, temp_project_dir):
        """Test directory detection methods."""
        (temp_project_dir / "src").mkdir()
        (temp_project_dir / "tests").mkdir()
        (temp_project_dir / "node_modules").mkdir()
        
        detector = ProjectDetector(temp_project_dir)
        
        assert detector._has_directory("src")
        assert detector._has_directory("tests")
        assert detector._has_directory("node_modules")
        assert not detector._has_directory("nonexistent")
    
    def test_python_features_detection(self, temp_project_dir):
        """Test Python-specific feature detection."""
        # Create various Python files
        (temp_project_dir / "requirements.txt").touch()
        (temp_project_dir / "pyproject.toml").touch()
        (temp_project_dir / "pytest.ini").touch()
        (temp_project_dir / "setup.py").touch()
        
        detector = ProjectDetector(temp_project_dir)
        features = detector._get_python_features()
        
        assert 'pip requirements' in features
        assert 'modern packaging' in features
        assert 'pytest' in features
        assert 'setuptools' in features
    
    def test_javascript_package_manager_detection(self, temp_project_dir):
        """Test JavaScript package manager detection."""
        # Test yarn detection
        (temp_project_dir / "yarn.lock").touch()
        detector = ProjectDetector(temp_project_dir)
        managers = detector._get_javascript_package_managers()
        assert 'yarn' in managers
        
        # Clean up and test npm detection
        (temp_project_dir / "yarn.lock").unlink()
        (temp_project_dir / "package-lock.json").touch()
        detector = ProjectDetector(temp_project_dir)
        managers = detector._get_javascript_package_managers()
        assert 'npm' in managers
    
    def test_mixed_project_detection(self, temp_project_dir):
        """Test detection when multiple project types are present."""
        # Create files for multiple project types
        (temp_project_dir / "package.json").write_text('{"name": "test"}')
        (temp_project_dir / "tsconfig.json").write_text('{}')
        (temp_project_dir / "index.ts").touch()
        (temp_project_dir / "requirements.txt").touch()  # Also has Python files
        (temp_project_dir / "script.py").touch()
        
        detector = ProjectDetector(temp_project_dir)
        result = detector.detect_project_type()
        
        # TypeScript should win due to higher confidence from tsconfig.json
        assert result['type'] == 'typescript'
        assert result['confidence'] > 70