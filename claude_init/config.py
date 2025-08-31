"""
Configuration management module.
Manages templates and configuration data for different project types.
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional


class ConfigManager:
    """Manages configuration templates and settings."""
    
    def __init__(self):
        self.templates_dir = Path(__file__).parent / 'templates'
    
    def get_claude_md_template(self, project_type: str) -> str:
        """Get CLAUDE.md template for specific project type."""
        
        base_template = """# {project_name}

## Project Overview

This is a {project_type} project configured for use with Claude Code.

**Project Type:** {project_type}  
**Generated:** {date}

## Project Structure

```
{project_structure}
```

## Development Commands

{development_commands}

## Claude Configuration

### Code Style Guidelines

{code_style_guidelines}

### Testing Instructions

{testing_instructions}

### Build and Deployment

{build_deployment}

## Getting Started

{getting_started}

## Notes for Claude

{claude_notes}
"""
        
        # Get project-specific content
        project_structure = self._get_project_structure(project_type)
        development_commands = self._get_development_commands(project_type)
        code_style_guidelines = self._get_code_style_guidelines(project_type)
        testing_instructions = self._get_testing_instructions(project_type)
        build_deployment = self._get_build_deployment(project_type)
        getting_started = self._get_getting_started(project_type)
        claude_notes = self._get_claude_notes(project_type)
        
        return base_template.format(
            project_name="{project_name}",
            project_type="{project_type}",
            date="{date}",
            project_structure=project_structure,
            development_commands=development_commands,
            code_style_guidelines=code_style_guidelines,
            testing_instructions=testing_instructions,
            build_deployment=build_deployment,
            getting_started=getting_started,
            claude_notes=claude_notes
        )
    
    def _get_project_structure(self, project_type: str) -> str:
        """Get project structure documentation for specific type."""
        structures = {
            'python': """
├── src/                    # Source code
├── tests/                  # Test files
├── requirements.txt        # Dependencies
├── pyproject.toml         # Project configuration
├── README.md              # Project documentation
└── CLAUDE.md              # This file
""",
            'javascript': """
├── src/                    # Source code
├── tests/                  # Test files
├── package.json           # Dependencies and scripts
├── package-lock.json      # Dependency lock file
├── README.md              # Project documentation
└── CLAUDE.md              # This file
""",
            'typescript': """
├── src/                    # Source code
├── tests/                  # Test files
├── tsconfig.json          # TypeScript configuration
├── package.json           # Dependencies and scripts
├── package-lock.json      # Dependency lock file
├── README.md              # Project documentation
└── CLAUDE.md              # This file
""",
            'rust': """
├── src/                    # Source code
│   └── main.rs            # Main entry point
├── tests/                  # Integration tests
├── Cargo.toml             # Project configuration
├── Cargo.lock             # Dependency lock file
├── README.md              # Project documentation
└── CLAUDE.md              # This file
""",
            'go': """
├── cmd/                    # Main applications
├── pkg/                    # Library code
├── internal/              # Private application code
├── tests/                 # Test files
├── go.mod                 # Module definition
├── go.sum                 # Dependency checksums
├── README.md              # Project documentation
└── CLAUDE.md              # This file
""",
            'java': """
├── src/
│   ├── main/java/         # Main source code
│   └── test/java/         # Test code
├── pom.xml or build.gradle # Build configuration
├── README.md              # Project documentation
└── CLAUDE.md              # This file
""",
            'generic': """
├── src/                    # Source code
├── tests/                  # Test files
├── docs/                   # Documentation
├── README.md              # Project documentation
└── CLAUDE.md              # This file
"""
        }
        return structures.get(project_type, structures['generic']).strip()
    
    def _get_development_commands(self, project_type: str) -> str:
        """Get development commands for specific project type."""
        commands = {
            'python': """
- **Install dependencies:** `pip install -r requirements.txt` or `pip install -e .`
- **Run tests:** `{test_command}`
- **Format code:** `{format_command}`
- **Lint code:** `{lint_command}`
- **Build:** `{build_command}`
""",
            'javascript': """
- **Install dependencies:** `npm install`
- **Start development:** `npm run dev`
- **Run tests:** `{test_command}`
- **Format code:** `{format_command}`
- **Lint code:** `{lint_command}`
- **Build:** `{build_command}`
""",
            'typescript': """
- **Install dependencies:** `npm install`
- **Start development:** `npm run dev`
- **Run tests:** `{test_command}`
- **Type check:** `npx tsc --noEmit`
- **Format code:** `{format_command}`
- **Lint code:** `{lint_command}`
- **Build:** `{build_command}`
""",
            'rust': """
- **Build:** `{build_command}`
- **Run:** `cargo run`
- **Test:** `{test_command}`
- **Format:** `{format_command}`
- **Lint:** `{lint_command}`
- **Check:** `cargo check`
""",
            'go': """
- **Build:** `{build_command}`
- **Run:** `go run main.go`
- **Test:** `{test_command}`
- **Format:** `{format_command}`
- **Lint:** `{lint_command}`
- **Vet:** `go vet ./...`
""",
            'java': """
- **Build:** `{build_command}`
- **Test:** `{test_command}`
- **Clean:** `mvn clean` or `./gradlew clean`
- **Format:** `{format_command}`
- **Lint:** `{lint_command}`
""",
            'generic': """
- **Build:** `{build_command}`
- **Test:** `{test_command}`
- **Format:** `{format_command}`
- **Lint:** `{lint_command}`
"""
        }
        return commands.get(project_type, commands['generic']).strip()
    
    def _get_code_style_guidelines(self, project_type: str) -> str:
        """Get code style guidelines for specific project type."""
        guidelines = {
            'python': """
- Follow PEP 8 style guidelines
- Use type hints where appropriate
- Maximum line length: 88 characters (Black default)
- Use docstrings for functions and classes
- Organize imports with isort
""",
            'javascript': """
- Use ES6+ features where appropriate
- Prefer const/let over var
- Use semicolons consistently
- Maximum line length: 80-100 characters
- Use JSDoc for function documentation
""",
            'typescript': """
- Use strict TypeScript configuration
- Prefer explicit types over any
- Use interfaces for object shapes
- Maximum line length: 80-100 characters
- Use TSDoc for function documentation
""",
            'rust': """
- Follow Rust standard formatting (rustfmt)
- Use meaningful variable names
- Prefer explicit error handling
- Document public APIs with doc comments
- Run clippy for additional linting
""",
            'go': """
- Follow Go standard formatting (gofmt)
- Use goimports for import organization
- Write effective Go (follow Go conventions)
- Document public APIs with comments
- Keep functions and files reasonably sized
""",
            'java': """
- Follow Java coding conventions
- Use meaningful variable and method names
- Maximum line length: 100-120 characters
- Use Javadoc for public APIs
- Organize imports properly
""",
            'generic': """
- Maintain consistent indentation
- Use meaningful variable names
- Write clear, readable code
- Document complex logic
- Follow language-specific conventions
"""
        }
        return guidelines.get(project_type, guidelines['generic']).strip()
    
    def _get_testing_instructions(self, project_type: str) -> str:
        """Get testing instructions for specific project type."""
        instructions = {
            'python': """
- Write unit tests using pytest
- Place tests in `tests/` directory
- Use descriptive test names
- Aim for good test coverage
- Mock external dependencies
""",
            'javascript': """
- Write unit tests using Jest or preferred framework
- Place tests alongside source files or in `tests/` directory
- Use descriptive test names
- Test both happy paths and edge cases
- Mock external dependencies and APIs
""",
            'typescript': """
- Write unit tests using Jest or preferred framework
- Ensure tests are properly typed
- Place tests alongside source files or in `tests/` directory
- Test interfaces and type definitions
- Mock external dependencies and APIs
""",
            'rust': """
- Write unit tests using built-in test framework
- Place unit tests in the same file as the code
- Put integration tests in `tests/` directory
- Use `cargo test` to run all tests
- Test error conditions and edge cases
""",
            'go': """
- Write unit tests using built-in testing package
- Name test files with `_test.go` suffix
- Use table-driven tests for multiple scenarios
- Place tests alongside source files
- Run tests with `go test ./...`
""",
            'java': """
- Write unit tests using JUnit
- Place tests in `src/test/java/` directory
- Use meaningful test method names
- Test both positive and negative cases
- Use mocking frameworks for dependencies
""",
            'generic': """
- Write comprehensive unit tests
- Test edge cases and error conditions
- Use appropriate testing frameworks
- Maintain good test coverage
- Keep tests simple and focused
"""
        }
        return instructions.get(project_type, instructions['generic']).strip()
    
    def _get_build_deployment(self, project_type: str) -> str:
        """Get build and deployment instructions for specific project type."""
        instructions = {
            'python': """
- Package using setuptools or poetry
- Create requirements.txt for dependencies
- Use virtual environments for isolation
- Consider Docker for containerization
- Deploy to PyPI for library distribution
""",
            'javascript': """
- Build using webpack, rollup, or similar
- Use npm scripts for build automation
- Optimize bundles for production
- Consider Docker for containerization
- Deploy to npm for package distribution
""",
            'typescript': """
- Compile TypeScript to JavaScript
- Generate type declaration files
- Use build tools like webpack or rollup
- Optimize bundles for production
- Deploy compiled code, not TypeScript source
""",
            'rust': """
- Build release version with `cargo build --release`
- Use cargo features for conditional compilation
- Consider cross-compilation for different targets
- Package with `cargo package`
- Publish to crates.io if it's a library
""",
            'go': """
- Build with `go build` for single binary
- Use build tags for conditional compilation
- Cross-compile for different platforms
- Consider using Go modules for dependencies
- Deploy single binary - no runtime dependencies
""",
            'java': """
- Build with Maven or Gradle
- Create executable JAR files
- Use build profiles for different environments
- Consider containerization with Docker
- Deploy to artifact repositories
""",
            'generic': """
- Use appropriate build tools for the language
- Create reproducible builds
- Optimize for production deployment
- Document deployment procedures
- Consider containerization strategies
"""
        }
        return instructions.get(project_type, instructions['generic']).strip()
    
    def _get_getting_started(self, project_type: str) -> str:
        """Get getting started instructions for specific project type."""
        instructions = {
            'python': """
1. Create and activate virtual environment: `python -m venv venv && source venv/bin/activate`
2. Install dependencies: `pip install -r requirements.txt`
3. Run tests to verify setup: `pytest`
4. Start development!
""",
            'javascript': """
1. Install Node.js (version specified in .nvmrc if present)
2. Install dependencies: `npm install`
3. Start development server: `npm run dev`
4. Run tests to verify setup: `npm test`
""",
            'typescript': """
1. Install Node.js (version specified in .nvmrc if present)
2. Install dependencies: `npm install`
3. Compile TypeScript: `npx tsc`
4. Start development server: `npm run dev`
5. Run tests to verify setup: `npm test`
""",
            'rust': """
1. Install Rust toolchain via rustup
2. Build the project: `cargo build`
3. Run tests: `cargo test`
4. Start development with `cargo run`
""",
            'go': """
1. Install Go (version specified in go.mod)
2. Download dependencies: `go mod download`
3. Build the project: `go build`
4. Run tests: `go test ./...`
""",
            'java': """
1. Install JDK (version specified in build file)
2. Install Maven or Gradle
3. Download dependencies: `mvn dependency:resolve` or `./gradlew build`
4. Run tests: `mvn test` or `./gradlew test`
""",
            'generic': """
1. Install required runtime and dependencies
2. Follow project-specific setup instructions
3. Run tests to verify setup
4. Start development!
"""
        }
        return instructions.get(project_type, instructions['generic']).strip()
    
    def _get_claude_notes(self, project_type: str) -> str:
        """Get Claude-specific notes for the project type."""
        notes = {
            'python': """
- When writing Python code, prefer type hints and modern Python features
- Use dataclasses or Pydantic for data structures
- Follow PEP 8 and use tools like black, isort, and mypy
- Write docstrings in Google or NumPy style
""",
            'javascript': """
- Use modern ES6+ syntax and features
- Prefer async/await over promise chains
- Use destructuring and spread operators appropriately
- Consider using JSDoc for better code documentation
""",
            'typescript': """
- Always use proper TypeScript types
- Avoid 'any' type unless absolutely necessary
- Use interfaces and type aliases for better code organization
- Enable strict mode in TypeScript configuration
""",
            'rust': """
- Embrace Rust's ownership system and borrowing
- Use proper error handling with Result and Option types
- Follow Rust naming conventions (snake_case for variables, PascalCase for types)
- Write idiomatic Rust code following community best practices
""",
            'go': """
- Follow Go conventions: simple, readable, and efficient code
- Use proper error handling (avoid panic in library code)
- Keep interfaces small and focused
- Use go fmt and go vet regularly
""",
            'java': """
- Follow Java naming conventions and coding standards
- Use appropriate design patterns where beneficial
- Prefer composition over inheritance
- Use proper exception handling and logging
""",
            'generic': """
- Write clean, readable, and maintainable code
- Follow language-specific conventions and best practices
- Include appropriate comments and documentation
- Test your code thoroughly
"""
        }
        return notes.get(project_type, notes['generic']).strip()
    
    def get_vscode_settings(self, project_type: str) -> Dict[str, Any]:
        """Get VS Code settings for specific project type."""
        base_settings = {
            "files.trimTrailingWhitespace": True,
            "files.insertFinalNewline": True,
            "editor.formatOnSave": True,
            "editor.codeActionsOnSave": {
                "source.organizeImports": True
            }
        }
        
        type_specific = {
            'python': {
                "python.defaultInterpreterPath": "./venv/bin/python",
                "python.linting.enabled": True,
                "python.linting.pylintEnabled": False,
                "python.linting.flake8Enabled": True,
                "python.formatting.provider": "black",
                "python.sortImports.args": ["--profile", "black"],
                "[python]": {
                    "editor.defaultFormatter": "ms-python.black-formatter",
                    "editor.formatOnSave": True,
                    "editor.codeActionsOnSave": {
                        "source.organizeImports": True
                    }
                }
            },
            'javascript': {
                "[javascript]": {
                    "editor.defaultFormatter": "esbenp.prettier-vscode"
                },
                "eslint.validate": ["javascript"],
                "eslint.autoFixOnSave": True
            },
            'typescript': {
                "[typescript]": {
                    "editor.defaultFormatter": "esbenp.prettier-vscode"
                },
                "[typescriptreact]": {
                    "editor.defaultFormatter": "esbenp.prettier-vscode"
                },
                "typescript.preferences.importModuleSpecifier": "relative",
                "eslint.validate": ["typescript", "typescriptreact"],
                "eslint.autoFixOnSave": True
            },
            'rust': {
                "[rust]": {
                    "editor.defaultFormatter": "rust-lang.rust-analyzer"
                },
                "rust-analyzer.checkOnSave.command": "clippy"
            },
            'go': {
                "[go]": {
                    "editor.insertSpaces": False,
                    "editor.formatOnSave": True,
                    "editor.codeActionsOnSave": {
                        "source.organizeImports": True
                    }
                },
                "go.formatTool": "goimports",
                "go.lintTool": "golangci-lint"
            },
            'java': {
                "[java]": {
                    "editor.defaultFormatter": "redhat.java"
                },
                "java.format.settings.url": ".vscode/java-formatter.xml"
            }
        }
        
        settings = base_settings.copy()
        if project_type in type_specific:
            settings.update(type_specific[project_type])
        
        return settings
    
    def get_vscode_tasks(self, project_type: str) -> Optional[Dict[str, Any]]:
        """Get VS Code tasks for specific project type."""
        tasks = {
            'python': {
                "version": "2.0.0",
                "tasks": [
                    {
                        "label": "Run Tests",
                        "type": "shell",
                        "command": "pytest",
                        "group": "test",
                        "presentation": {
                            "echo": True,
                            "reveal": "always",
                            "focus": False,
                            "panel": "shared"
                        }
                    },
                    {
                        "label": "Format Code",
                        "type": "shell",
                        "command": "black",
                        "args": ["."],
                        "group": "build"
                    },
                    {
                        "label": "Lint Code",
                        "type": "shell",
                        "command": "flake8",
                        "args": ["."],
                        "group": "test"
                    }
                ]
            },
            'javascript': {
                "version": "2.0.0",
                "tasks": [
                    {
                        "label": "Run Tests",
                        "type": "shell",
                        "command": "npm",
                        "args": ["test"],
                        "group": "test"
                    },
                    {
                        "label": "Build",
                        "type": "shell",
                        "command": "npm",
                        "args": ["run", "build"],
                        "group": "build"
                    },
                    {
                        "label": "Lint",
                        "type": "shell",
                        "command": "npm",
                        "args": ["run", "lint"],
                        "group": "test"
                    }
                ]
            },
            'typescript': {
                "version": "2.0.0",
                "tasks": [
                    {
                        "label": "TypeScript Compile",
                        "type": "shell",
                        "command": "npx",
                        "args": ["tsc"],
                        "group": "build"
                    },
                    {
                        "label": "Run Tests",
                        "type": "shell",
                        "command": "npm",
                        "args": ["test"],
                        "group": "test"
                    }
                ]
            },
            'rust': {
                "version": "2.0.0",
                "tasks": [
                    {
                        "label": "Cargo Build",
                        "type": "shell",
                        "command": "cargo",
                        "args": ["build"],
                        "group": "build"
                    },
                    {
                        "label": "Cargo Test",
                        "type": "shell",
                        "command": "cargo",
                        "args": ["test"],
                        "group": "test"
                    },
                    {
                        "label": "Cargo Clippy",
                        "type": "shell",
                        "command": "cargo",
                        "args": ["clippy"],
                        "group": "test"
                    }
                ]
            },
            'go': {
                "version": "2.0.0",
                "tasks": [
                    {
                        "label": "Go Build",
                        "type": "shell",
                        "command": "go",
                        "args": ["build"],
                        "group": "build"
                    },
                    {
                        "label": "Go Test",
                        "type": "shell",
                        "command": "go",
                        "args": ["test", "./..."],
                        "group": "test"
                    }
                ]
            }
        }
        
        return tasks.get(project_type)
    
    def get_pre_commit_config(self, project_type: str) -> Optional[str]:
        """Get pre-commit configuration for specific project type."""
        configs = {
            'python': """repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
      
  - repo: https://github.com/psf/black
    rev: 23.3.0
    hooks:
      - id: black
      
  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort
        args: ["--profile", "black"]
        
  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8
""",
            'javascript': """repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-json
      
  - repo: https://github.com/pre-commit/mirrors-prettier
    rev: v3.0.0
    hooks:
      - id: prettier
        
  - repo: https://github.com/pre-commit/mirrors-eslint
    rev: v8.44.0
    hooks:
      - id: eslint
        files: \\.[jt]sx?$
        types: [file]
""",
            'rust': """repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      
  - repo: local
    hooks:
      - id: cargo-fmt
        name: cargo fmt
        description: Format files with rustfmt.
        entry: bash -c 'cargo fmt -- --check'
        language: system
        files: \\.rs$
        pass_filenames: false
        
      - id: cargo-clippy
        name: cargo clippy
        description: Lint rust sources
        entry: bash -c 'cargo clippy --all-targets --all-features -- -D warnings'
        language: system
        files: \\.rs$
        pass_filenames: false
"""
        }
        
        return configs.get(project_type)
    
    def get_code_style_config(self, project_type: str, style_tool: str) -> Dict[str, Any]:
        """Get code style configuration files for specific tool."""
        configs = {}
        
        if project_type == 'python':
            if style_tool == 'black':
                configs['pyproject.toml'] = """[tool.black]
line-length = 88
target-version = ['py38']
include = '\\.pyi?$'
extend-exclude = '''
/(
  # directories
  \\.eggs
  | \\.git
  | \\.hg
  | \\.mypy_cache
  | \\.nox
  | \\.tox
  | \\.venv
  | build
  | dist
)/
'''
"""
            elif style_tool == 'ruff':
                configs['ruff.toml'] = """# Ruff configuration
line-length = 88
target-version = "py38"

[lint]
select = [
    "E",  # pycodestyle errors
    "W",  # pycodestyle warnings
    "F",  # pyflakes
    "I",  # isort
    "B",  # flake8-bugbear
    "C4", # flake8-comprehensions
    "UP", # pyupgrade
]
ignore = []

[lint.isort]
known-first-party = ["your_package_name"]

[format]
quote-style = "double"
indent-style = "space"
skip-string-normalization = false
line-ending = "auto"
"""
        
        elif project_type in ['javascript', 'typescript']:
            if style_tool == 'prettier':
                configs['.prettierrc'] = {
                    "semi": True,
                    "trailingComma": "es5",
                    "singleQuote": False,
                    "printWidth": 80,
                    "tabWidth": 2,
                    "useTabs": False
                }
                
            elif style_tool == 'eslint':
                configs['.eslintrc.json'] = {
                    "env": {
                        "browser": True,
                        "es2021": True,
                        "node": True
                    },
                    "extends": [
                        "eslint:recommended",
                        "@typescript-eslint/recommended" if project_type == 'typescript' else None
                    ],
                    "parser": "@typescript-eslint/parser" if project_type == 'typescript' else None,
                    "parserOptions": {
                        "ecmaVersion": "latest",
                        "sourceType": "module"
                    },
                    "plugins": [
                        "@typescript-eslint" if project_type == 'typescript' else None
                    ],
                    "rules": {
                        "indent": ["error", 2],
                        "linebreak-style": ["error", "unix"],
                        "quotes": ["error", "double"],
                        "semi": ["error", "always"]
                    }
                }
                # Remove None values
                configs['.eslintrc.json'] = {k: v for k, v in configs['.eslintrc.json'].items() if v is not None}
                configs['.eslintrc.json']['extends'] = [x for x in configs['.eslintrc.json']['extends'] if x is not None]
                configs['.eslintrc.json']['plugins'] = [x for x in configs['.eslintrc.json']['plugins'] if x is not None]
        
        return configs