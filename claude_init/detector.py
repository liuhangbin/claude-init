"""
Project type detection module.
Automatically detects project type and features based on files and directory structure.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Set, Optional


class ProjectDetector:
    """Detects project type and features from directory structure and files."""
    
    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.files = set()
        self.directories = set()
        self._scan_project()
        
    def is_empty_project(self) -> bool:
        """Check if the project directory is empty or nearly empty."""
        # Consider project empty if it has no code files or only basic files
        ignore_files = {'.DS_Store', 'Thumbs.db', '.gitkeep', 'README.md', 'LICENSE', '.gitignore'}
        ignore_dirs = {'.git', '__pycache__', '.vscode', '.idea'}
        
        significant_files = [f for f in self.files if f.name not in ignore_files]
        significant_dirs = [d for d in self.directories if d.name not in ignore_dirs]
        
        # Project is empty if no significant files and no significant directories
        return len(significant_files) == 0 and len(significant_dirs) == 0
    
    def detect_version_control(self) -> Dict[str, any]:
        """Detect existing version control systems."""
        vcs_info = {
            'git': self._has_directory('.git'),
            'svn': self._has_directory('.svn'),
            'hg': self._has_directory('.hg'),
            'detected': None
        }
        
        if vcs_info['git']:
            vcs_info['detected'] = 'git'
        elif vcs_info['svn']:
            vcs_info['detected'] = 'svn'
        elif vcs_info['hg']:
            vcs_info['detected'] = 'hg'
            
        return vcs_info
    
    def _scan_project(self) -> None:
        """Scan project directory to collect files and directories."""
        try:
            for item in self.project_path.rglob('*'):
                if item.is_file():
                    self.files.add(item.relative_to(self.project_path))
                elif item.is_dir():
                    self.directories.add(item.relative_to(self.project_path))
        except PermissionError:
            # Handle permission errors gracefully
            pass
    
    def _has_file(self, filename: str) -> bool:
        """Check if project has a specific file."""
        return any(f.name == filename for f in self.files)
    
    def _has_files(self, filenames: List[str]) -> bool:
        """Check if project has any of the specified files."""
        return any(self._has_file(f) for f in filenames)
    
    def _has_extension(self, extension: str) -> bool:
        """Check if project has files with specific extension."""
        return any(f.suffix == extension for f in self.files)

    def _has_extensions(self, extensions: List[str]) -> bool:
        """Check if project has files with any of the specified extensions."""
        return any(self._has_extension(ext) for ext in extensions)

    def _has_directory(self, dirname: str) -> bool:
        """Check if project has a specific directory."""
        return any(d.name == dirname for d in self.directories)

    def _has_directories(self, dirnames: List[str]) -> bool:
        """Check if project has any of the specified directories."""
        return any(self._has_directory(dirname) for dirname in dirnames)

    def detect_project_type(self) -> Dict[str, any]:
        """
        Detect project type based on files and directory structure.
        
        Returns:
            Dict containing project type, confidence, and detected features
        """
        results = {
            'type': 'unknown',
            'confidence': 0,
            'features': [],
            'package_managers': [],
            'frameworks': [],
            'tools': []
        }
        
        # Python detection
        python_score = self._detect_python()
        if python_score > results['confidence']:
            results.update({
                'type': 'python',
                'confidence': python_score,
                'features': self._get_python_features(),
                'package_managers': self._get_python_package_managers(),
                'frameworks': self._get_python_frameworks(),
                'tools': self._get_python_tools()
            })
        
        # JavaScript/Node.js detection
        js_score = self._detect_javascript()
        if js_score > results['confidence']:
            results.update({
                'type': 'javascript',
                'confidence': js_score,
                'features': self._get_javascript_features(),
                'package_managers': self._get_javascript_package_managers(),
                'frameworks': self._get_javascript_frameworks(),
                'tools': self._get_javascript_tools()
            })
        
        # TypeScript detection
        ts_score = self._detect_typescript()
        if ts_score > results['confidence']:
            results.update({
                'type': 'typescript',
                'confidence': ts_score,
                'features': self._get_typescript_features(),
                'package_managers': self._get_javascript_package_managers(),
                'frameworks': self._get_typescript_frameworks(),
                'tools': self._get_typescript_tools()
            })
        
        # Rust detection
        rust_score = self._detect_rust()
        if rust_score > results['confidence']:
            results.update({
                'type': 'rust',
                'confidence': rust_score,
                'features': self._get_rust_features(),
                'package_managers': ['cargo'],
                'frameworks': self._get_rust_frameworks(),
                'tools': self._get_rust_tools()
            })
        
        # Go detection
        go_score = self._detect_go()
        if go_score > results['confidence']:
            results.update({
                'type': 'go',
                'confidence': go_score,
                'features': self._get_go_features(),
                'package_managers': ['go modules'],
                'frameworks': self._get_go_frameworks(),
                'tools': self._get_go_tools()
            })
        
        # Java detection
        java_score = self._detect_java()
        if java_score > results['confidence']:
            results.update({
                'type': 'java',
                'confidence': java_score,
                'features': self._get_java_features(),
                'package_managers': self._get_java_package_managers(),
                'frameworks': self._get_java_frameworks(),
                'tools': self._get_java_tools()
            })

        # Frontend detection
        frontend_score = self._detect_frontend()
        if frontend_score > results['confidence']:
            results.update({
                'type': 'frontend',
                'confidence': frontend_score,
                'features': self._get_frontend_features(),
                'package_managers': self._get_frontend_package_managers(),
                'frameworks': self._get_frontend_frameworks(),
                'tools': self._get_frontend_tools()
            })

        return results
    
    def _detect_python(self) -> int:
        """Detect Python project and return confidence score."""
        score = 0
        
        # High confidence indicators
        if self._has_files(['requirements.txt', 'pyproject.toml', 'setup.py', 'Pipfile']):
            score += 80
        
        # Medium confidence indicators
        if self._has_extension('.py'):
            score += 60
        
        if self._has_files(['setup.cfg', 'tox.ini', 'pytest.ini']):
            score += 40
        
        # Low confidence indicators
        if self._has_directory('venv') or self._has_directory('.venv'):
            score += 20
        
        if self._has_files(['.python-version', 'runtime.txt']):
            score += 20
        
        return min(score, 100)
    
    def _detect_javascript(self) -> int:
        """Detect JavaScript/Node.js project and return confidence score."""
        score = 0
        
        # High confidence indicators
        if self._has_file('package.json'):
            score += 80
        
        # Medium confidence indicators
        if self._has_extension('.js') or self._has_extension('.jsx'):
            score += 60
        
        if self._has_files(['yarn.lock', 'package-lock.json']):
            score += 40
        
        # Low confidence indicators
        if self._has_directory('node_modules'):
            score += 20
        
        if self._has_files(['.nvmrc', '.node-version']):
            score += 20
        
        return min(score, 100)
    
    def _detect_typescript(self) -> int:
        """Detect TypeScript project and return confidence score."""
        score = 0
        
        # High confidence indicators
        if self._has_file('tsconfig.json'):
            score += 80
        
        # Medium confidence indicators
        if self._has_extension('.ts') or self._has_extension('.tsx'):
            score += 70
        
        # Boost if also has JS indicators
        if self._has_file('package.json'):
            score += 30
        
        return min(score, 100)
    
    def _detect_rust(self) -> int:
        """Detect Rust project and return confidence score."""
        score = 0
        
        # High confidence indicators
        if self._has_file('Cargo.toml'):
            score += 90
        
        # Medium confidence indicators
        if self._has_extension('.rs'):
            score += 70
        
        if self._has_file('Cargo.lock'):
            score += 30
        
        return min(score, 100)
    
    def _detect_go(self) -> int:
        """Detect Go project and return confidence score."""
        score = 0
        
        # High confidence indicators
        if self._has_file('go.mod'):
            score += 90
        
        # Medium confidence indicators
        if self._has_extension('.go'):
            score += 70
        
        if self._has_file('go.sum'):
            score += 30
        
        return min(score, 100)
    
    def _detect_java(self) -> int:
        """Detect Java project and return confidence score."""
        score = 0
        
        # High confidence indicators
        if self._has_files(['pom.xml', 'build.gradle', 'build.gradle.kts']):
            score += 80
        
        # Medium confidence indicators
        if self._has_extension('.java'):
            score += 70
        
        if self._has_directory('src/main/java'):
            score += 40
        
        return min(score, 100)

    def _detect_frontend(self) -> int:
        """Detect Frontend project and return confidence score."""
        score = 0

        # High confidence indicators
        if self._has_files(['index.html', 'package.json']):
            score += 90

        if self._has_file('index.html'):
            score += 80

        # Medium confidence indicators
        if self._has_extensions(['.html', '.css', '.js']):
            score += 60

        if self._has_files(['webpack.config.js', 'vite.config.js', 'rollup.config.js']):
            score += 50

        if self._has_directories(['src', 'public', 'dist', 'build']):
            score += 40

        # Low confidence indicators
        if self._has_extensions(['.scss', '.sass', '.less', '.styl']):
            score += 30

        if self._has_files(['.gitignore', 'README.md']):
            score += 10

        return min(score, 100)

    def _get_python_features(self) -> List[str]:
        """Get detected Python-specific features."""
        features = []
        
        if self._has_file('requirements.txt'):
            features.append('pip requirements')
        if self._has_file('pyproject.toml'):
            features.append('modern packaging')
        if self._has_file('setup.py'):
            features.append('setuptools')
        if self._has_file('Pipfile'):
            features.append('pipenv')
        if self._has_files(['pytest.ini', 'conftest.py']):
            features.append('pytest')
        if self._has_file('tox.ini'):
            features.append('tox testing')
        if self._has_files(['.flake8', 'setup.cfg']):
            features.append('flake8 linting')
        if self._has_file('mypy.ini'):
            features.append('type checking')
        
        return features
    
    def _get_python_package_managers(self) -> List[str]:
        """Get detected Python package managers."""
        managers = []
        
        # Check for specific package manager indicators
        if self._has_file('uv.lock') or self._has_file('.python-version'):
            managers.append('uv')
        if self._has_file('poetry.lock') or self._has_file('poetry.toml'):
            managers.append('poetry')
        if self._has_file('Pipfile') or self._has_file('Pipfile.lock'):
            managers.append('pipenv')
        if self._has_file('conda.yaml') or self._has_file('environment.yml'):
            managers.append('conda')
        if self._has_file('pdm.lock'):
            managers.append('pdm')
        if self._has_file('requirements.txt') and not managers:
            managers.append('pip')
        if self._has_file('pyproject.toml') and not managers:
            managers.append('pip/setuptools')
        
        return managers or ['pip']
    
    def get_available_package_managers(self, project_type: str) -> List[str]:
        """Get list of available package managers for a project type."""
        managers = {
            'python': ['uv', 'poetry', 'pipenv', 'conda', 'pdm', 'pip'],
            'javascript': ['npm', 'yarn', 'pnpm', 'bun'],
            'typescript': ['npm', 'yarn', 'pnpm', 'bun'],
            'rust': ['cargo'],
            'go': ['go mod'],
            'java': ['maven', 'gradle', 'sbt'],
            'generic': []
        }
        return managers.get(project_type, [])
    
    def _get_python_frameworks(self) -> List[str]:
        """Get detected Python frameworks."""
        frameworks = []
        
        # Check for common framework files/directories
        if self._has_file('manage.py') or self._has_directory('django'):
            frameworks.append('Django')
        if self._has_directory('flask') or any('flask' in str(f).lower() for f in self.files):
            frameworks.append('Flask')
        if self._has_directory('fastapi') or any('fastapi' in str(f).lower() for f in self.files):
            frameworks.append('FastAPI')
        
        return frameworks
    
    def _get_python_tools(self) -> List[str]:
        """Get detected Python development tools."""
        tools = []
        
        if self._has_file('.black'):
            tools.append('black')
        if self._has_file('.isort.cfg'):
            tools.append('isort')
        if self._has_file('mypy.ini'):
            tools.append('mypy')
        if self._has_file('.pre-commit-config.yaml'):
            tools.append('pre-commit')
        
        return tools
    
    def _get_javascript_features(self) -> List[str]:
        """Get detected JavaScript features."""
        features = []
        
        if self._has_file('package.json'):
            features.append('npm package')
        if self._has_file('yarn.lock'):
            features.append('yarn')
        if self._has_files(['webpack.config.js', 'webpack.config.ts']):
            features.append('webpack')
        if self._has_files(['.babelrc', 'babel.config.js']):
            features.append('babel')
        if self._has_files(['.eslintrc', '.eslintrc.js', '.eslintrc.json']):
            features.append('eslint')
        
        return features
    
    def _get_javascript_package_managers(self) -> List[str]:
        """Get detected JavaScript package managers."""
        managers = []
        
        if self._has_file('yarn.lock'):
            managers.append('yarn')
        elif self._has_file('package-lock.json'):
            managers.append('npm')
        elif self._has_file('pnpm-lock.yaml'):
            managers.append('pnpm')
        
        return managers or ['npm']
    
    def _get_javascript_frameworks(self) -> List[str]:
        """Get detected JavaScript frameworks."""
        frameworks = []
        
        # Check package.json for dependencies if available
        package_json_path = self.project_path / 'package.json'
        if package_json_path.exists():
            try:
                with open(package_json_path) as f:
                    package_data = json.load(f)
                
                deps = {**package_data.get('dependencies', {}), **package_data.get('devDependencies', {})}
                
                if 'react' in deps:
                    frameworks.append('React')
                if 'vue' in deps:
                    frameworks.append('Vue')
                if '@angular/core' in deps:
                    frameworks.append('Angular')
                if 'express' in deps:
                    frameworks.append('Express')
                if 'next' in deps:
                    frameworks.append('Next.js')
                if 'nuxt' in deps:
                    frameworks.append('Nuxt.js')
                    
            except (json.JSONDecodeError, FileNotFoundError):
                pass
        
        return frameworks
    
    def _get_javascript_tools(self) -> List[str]:
        """Get detected JavaScript development tools."""
        tools = []
        
        if self._has_files(['.eslintrc', '.eslintrc.js', '.eslintrc.json']):
            tools.append('eslint')
        if self._has_files(['.prettierrc', 'prettier.config.js']):
            tools.append('prettier')
        if self._has_files(['jest.config.js', 'jest.config.json']):
            tools.append('jest')
        
        return tools
    
    def _get_typescript_features(self) -> List[str]:
        """Get detected TypeScript features."""
        features = self._get_javascript_features()
        
        if self._has_file('tsconfig.json'):
            features.append('typescript config')
        if self._has_extension('.tsx'):
            features.append('tsx/react')
        
        return features
    
    def _get_typescript_frameworks(self) -> List[str]:
        """Get detected TypeScript frameworks."""
        return self._get_javascript_frameworks()
    
    def _get_typescript_tools(self) -> List[str]:
        """Get detected TypeScript development tools."""
        tools = self._get_javascript_tools()
        
        if self._has_file('tsconfig.json'):
            tools.append('typescript')
        
        return tools
    
    def _get_rust_features(self) -> List[str]:
        """Get detected Rust features."""
        features = []
        
        if self._has_file('Cargo.toml'):
            features.append('cargo project')
        if self._has_directory('src'):
            features.append('source directory')
        if self._has_directory('tests'):
            features.append('test directory')
        
        return features
    
    def _get_rust_frameworks(self) -> List[str]:
        """Get detected Rust frameworks."""
        frameworks = []
        
        # Check Cargo.toml for dependencies
        cargo_toml_path = self.project_path / 'Cargo.toml'
        if cargo_toml_path.exists():
            try:
                import tomllib
                with open(cargo_toml_path, 'rb') as f:
                    cargo_data = tomllib.load(f)
                
                deps = cargo_data.get('dependencies', {})
                
                if 'tokio' in deps:
                    frameworks.append('Tokio')
                if 'actix-web' in deps:
                    frameworks.append('Actix Web')
                if 'warp' in deps:
                    frameworks.append('Warp')
                if 'rocket' in deps:
                    frameworks.append('Rocket')
                    
            except (ImportError, FileNotFoundError):
                pass
        
        return frameworks
    
    def _get_rust_tools(self) -> List[str]:
        """Get detected Rust development tools."""
        tools = []
        
        if self._has_file('rustfmt.toml'):
            tools.append('rustfmt')
        if self._has_file('clippy.toml'):
            tools.append('clippy')
        
        return tools
    
    def _get_go_features(self) -> List[str]:
        """Get detected Go features."""
        features = []
        
        if self._has_file('go.mod'):
            features.append('go modules')
        if self._has_file('go.sum'):
            features.append('dependency lock')
        if self._has_file('Makefile'):
            features.append('makefile build')
        
        return features
    
    def _get_go_frameworks(self) -> List[str]:
        """Get detected Go frameworks."""
        frameworks = []
        
        # Check go.mod for dependencies
        go_mod_path = self.project_path / 'go.mod'
        if go_mod_path.exists():
            try:
                with open(go_mod_path) as f:
                    content = f.read()
                
                if 'gin-gonic/gin' in content:
                    frameworks.append('Gin')
                if 'gorilla/mux' in content:
                    frameworks.append('Gorilla Mux')
                if 'labstack/echo' in content:
                    frameworks.append('Echo')
                if 'fiber' in content:
                    frameworks.append('Fiber')
                    
            except FileNotFoundError:
                pass
        
        return frameworks
    
    def _get_go_tools(self) -> List[str]:
        """Get detected Go development tools."""
        tools = []
        
        if self._has_file('.golangci.yml'):
            tools.append('golangci-lint')
        if self._has_file('Makefile'):
            tools.append('make')
        
        return tools
    
    def _get_java_features(self) -> List[str]:
        """Get detected Java features."""
        features = []
        
        if self._has_file('pom.xml'):
            features.append('maven project')
        if self._has_files(['build.gradle', 'build.gradle.kts']):
            features.append('gradle project')
        if self._has_directory('src/main/java'):
            features.append('standard layout')
        
        return features
    
    def _get_java_package_managers(self) -> List[str]:
        """Get detected Java package managers."""
        managers = []
        
        if self._has_file('pom.xml'):
            managers.append('maven')
        if self._has_files(['build.gradle', 'build.gradle.kts']):
            managers.append('gradle')
        
        return managers
    
    def _get_java_frameworks(self) -> List[str]:
        """Get detected Java frameworks."""
        frameworks = []
        
        # Check for common Spring files
        if self._has_files(['application.properties', 'application.yml']):
            frameworks.append('Spring Boot')
        
        return frameworks
    
    def _get_java_tools(self) -> List[str]:
        """Get detected Java development tools."""
        tools = []
        
        if self._has_file('checkstyle.xml'):
            tools.append('checkstyle')
        if self._has_file('spotbugs.xml'):
            tools.append('spotbugs')

        return tools

    def _get_frontend_features(self) -> List[str]:
        """Get detected Frontend-specific features."""
        features = []

        if self._has_file('index.html'):
            features.append('html')
        if self._has_extensions(['.css', '.scss', '.sass', '.less']):
            features.append('css')
        if self._has_extensions(['.js', '.jsx', '.ts', '.tsx']):
            features.append('javascript')
        if self._has_files(['webpack.config.js', 'webpack.config.ts']):
            features.append('webpack')
        if self._has_files(['vite.config.js', 'vite.config.ts']):
            features.append('vite')
        if self._has_files(['rollup.config.js', 'rollup.config.ts']):
            features.append('rollup')
        if self._has_files(['tailwind.config.js', 'tailwind.config.ts']):
            features.append('tailwind')

        return features

    def _get_frontend_package_managers(self) -> List[str]:
        """Get available Frontend package managers."""
        managers = []

        if self._has_file('package-lock.json'):
            managers.append('npm')
        if self._has_file('yarn.lock'):
            managers.append('yarn')
        if self._has_file('pnpm-lock.yaml'):
            managers.append('pnpm')
        if self._has_file('bun.lockb'):
            managers.append('bun')

        # Default to npm if package.json exists but no lock file
        if not managers and self._has_file('package.json'):
            managers.append('npm')

        return managers

    def _get_frontend_frameworks(self) -> List[str]:
        """Get detected Frontend frameworks."""
        frameworks = []

        # Check package.json for dependencies
        package_json_path = os.path.join(self.project_path, 'package.json')
        if os.path.exists(package_json_path):
            try:
                with open(package_json_path, 'r') as f:
                    data = json.load(f)
                    deps = {**data.get('dependencies', {}), **data.get('devDependencies', {})}

                    if 'react' in deps:
                        frameworks.append('react')
                    if 'vue' in deps:
                        frameworks.append('vue')
                    if '@angular/core' in deps:
                        frameworks.append('angular')
                    if 'svelte' in deps:
                        frameworks.append('svelte')
                    if 'next' in deps:
                        frameworks.append('next.js')
                    if 'nuxt' in deps:
                        frameworks.append('nuxt.js')
            except (FileNotFoundError, json.JSONDecodeError):
                pass

        return frameworks

    def _get_frontend_tools(self) -> List[str]:
        """Get detected Frontend development tools."""
        tools = []

        if self._has_files(['.eslintrc.js', '.eslintrc.json', '.eslintrc.yaml']):
            tools.append('eslint')
        if self._has_files(['.prettierrc', '.prettierrc.json', '.prettierrc.yaml']):
            tools.append('prettier')
        if self._has_files(['jest.config.js', 'jest.config.json']):
            tools.append('jest')
        if self._has_files(['vitest.config.js', 'vitest.config.ts']):
            tools.append('vitest')
        if self._has_files(['cypress.config.js', 'cypress.config.ts']):
            tools.append('cypress')
        if self._has_files(['playwright.config.js', 'playwright.config.ts']):
            tools.append('playwright')

        return tools