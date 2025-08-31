#!/usr/bin/env python3
"""
Compact CLAUDE.md generator with @import syntax support.
Creates modular documentation structure using external file references.
"""

from pathlib import Path
from typing import Dict, List, Optional


class CompactClaudeGenerator:
    """Generates compact CLAUDE.md files with @import syntax."""
    
    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.docs_dir = project_path / "docs" / "claude"
        
    def generate_compact_claude_md(self, config: Dict[str, any]) -> str:
        """Generate compact CLAUDE.md with @import references."""
        project_type = config.get('project_type', 'generic')
        package_manager = config.get('package_manager')
        
        claude_content = self._generate_base_structure(project_type, package_manager)
        
        # Add selected templates and commands as imports
        if config.get('selected_templates'):
            claude_content += self._generate_template_imports(config['selected_templates'])
        
        if config.get('selected_commands'):
            claude_content += self._generate_command_imports(config['selected_commands'])
        
        return claude_content
    
    def _generate_base_structure(self, project_type: str, package_manager: Optional[str]) -> str:
        """Generate the base CLAUDE.md structure with imports."""
        content = """# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

@docs/claude/project-overview.md

## Development Commands

@docs/claude/development-commands.md

## Code Style Guidelines

@docs/claude/code-style.md

## Architecture and Patterns

@docs/claude/architecture.md

"""
        
        # Add project-specific sections
        if project_type != 'generic':
            content += f"## {project_type.title()} Specific Guidelines\n\n"
            content += f"@docs/claude/{project_type}-guidelines.md\n\n"
        
        if package_manager:
            content += f"## Package Management ({package_manager})\n\n"
            content += f"@docs/claude/package-management.md\n\n"
        
        content += """## Testing Strategy

@docs/claude/testing.md

## Notes for Claude Code

@docs/claude/claude-notes.md
"""
        
        return content
    
    def _generate_template_imports(self, selected_templates: List[str]) -> str:
        """Generate import statements for selected templates."""
        content = "\n## Additional Templates\n\n"
        
        for i, template_id in enumerate(selected_templates, 1):
            content += f"### Template {i}\n\n"
            content += f"@docs/claude/templates/{template_id}.md\n\n"
        
        return content
    
    def _generate_command_imports(self, selected_commands: List[str]) -> str:
        """Generate import statements for selected commands."""
        content = "\n## Custom Commands\n\n"
        
        for i, command_id in enumerate(selected_commands, 1):
            content += f"### Command {i}\n\n"
            content += f"@docs/claude/commands/{command_id}.md\n\n"
        
        return content
    
    def create_docs_structure(self, config: Dict[str, any]) -> Dict[str, str]:
        """Create all the referenced documentation files."""
        project_type = config.get('project_type', 'generic')
        package_manager = config.get('package_manager')
        
        docs_files = {}
        
        # Base documentation files
        docs_files['project-overview.md'] = self._create_project_overview(config)
        docs_files['development-commands.md'] = self._create_development_commands(project_type, package_manager)
        docs_files['code-style.md'] = self._create_code_style(project_type)
        docs_files['architecture.md'] = self._create_architecture(project_type)
        docs_files['testing.md'] = self._create_testing_guide(project_type)
        docs_files['claude-notes.md'] = self._create_claude_notes(project_type)
        
        # Project-specific files
        if project_type != 'generic':
            docs_files[f'{project_type}-guidelines.md'] = self._create_language_guidelines(project_type)
        
        if package_manager:
            docs_files['package-management.md'] = self._create_package_management(package_manager, project_type)
        
        return docs_files
    
    def _create_project_overview(self, config: Dict[str, any]) -> str:
        """Create project overview documentation."""
        project_type = config.get('project_type', 'generic')
        package_manager = config.get('package_manager', 'none')
        
        return f"""# Project Overview

This is a {project_type} project configured for Claude Code development.

## Project Type
- **Language**: {project_type.title()}
- **Package Manager**: {package_manager or 'None specified'}
- **Version Control**: {config.get('version_control', 'git')}

## Key Features
- Claude Code optimized configuration
- Automated development workflow
- Code style enforcement
- Testing infrastructure

## Directory Structure

Add your project-specific directory structure here.
"""
    
    def _create_development_commands(self, project_type: str, package_manager: Optional[str]) -> str:
        """Create development commands documentation."""
        commands = {
            'python': {
                'uv': [
                    "uv sync  # Install dependencies",
                    "uv run pytest  # Run tests",
                    "uv run black .  # Format code",
                    "uv run ruff check .  # Lint code",
                    "uv build  # Build package"
                ],
                'poetry': [
                    "poetry install  # Install dependencies",
                    "poetry run pytest  # Run tests", 
                    "poetry run black .  # Format code",
                    "poetry run ruff check .  # Lint code",
                    "poetry build  # Build package"
                ],
                'pip': [
                    "pip install -r requirements.txt  # Install dependencies",
                    "python -m pytest  # Run tests",
                    "black .  # Format code", 
                    "ruff check .  # Lint code",
                    "python -m build  # Build package"
                ]
            },
            'javascript': {
                'npm': [
                    "npm install  # Install dependencies",
                    "npm test  # Run tests",
                    "npm run lint  # Lint code",
                    "npm run build  # Build project"
                ],
                'yarn': [
                    "yarn install  # Install dependencies", 
                    "yarn test  # Run tests",
                    "yarn lint  # Lint code",
                    "yarn build  # Build project"
                ],
                'pnpm': [
                    "pnpm install  # Install dependencies",
                    "pnpm test  # Run tests", 
                    "pnpm lint  # Lint code",
                    "pnpm build  # Build project"
                ]
            }
        }
        
        content = "# Development Commands\n\n"
        
        if project_type in commands and package_manager in commands[project_type]:
            cmd_list = commands[project_type][package_manager]
            for cmd in cmd_list:
                content += f"- **{cmd.split('#')[1].strip()}**: `{cmd.split('#')[0].strip()}`\n"
        else:
            content += "Add your project-specific development commands here.\n"
        
        content += "\n## Additional Commands\n\n"
        content += "- **Run single test**: Add specific test command\n"
        content += "- **Development server**: Add dev server command\n"
        content += "- **Code coverage**: Add coverage command\n"
        
        return content
    
    def _create_code_style(self, project_type: str) -> str:
        """Create code style documentation."""
        styles = {
            'python': """# Python Code Style

## Formatting
- Use Black for code formatting (88 character line length)
- Use isort for import sorting
- Use Ruff for linting

## Conventions
- Follow PEP 8 guidelines
- Use type hints for all functions
- Write docstrings for public APIs
- Use meaningful variable names

## Import Organization
1. Standard library imports
2. Third-party imports  
3. Local application imports
""",
            'javascript': """# JavaScript Code Style

## Formatting
- Use Prettier for code formatting
- Use ESLint for linting
- 2-space indentation

## Conventions
- Use const/let instead of var
- Use arrow functions where appropriate
- Use async/await over Promises
- Use meaningful variable names

## File Organization
- One component per file
- Use index.js for exports
- Group related functionality
""",
            'typescript': """# TypeScript Code Style

## Formatting
- Use Prettier for code formatting
- Use ESLint with TypeScript rules
- 2-space indentation

## Type Conventions
- Use explicit types for function parameters
- Use interfaces for object types
- Use type guards for runtime checks
- Avoid 'any' type when possible

## File Organization
- Use .ts for TypeScript files
- Use .tsx for React components
- Export types and interfaces
"""
        }
        
        return styles.get(project_type, "# Code Style\n\nAdd your project-specific code style guidelines here.")
    
    def _create_architecture(self, project_type: str) -> str:
        """Create architecture documentation."""
        return f"""# Architecture and Patterns

## Project Architecture

Describe your {project_type} project architecture here.

## Design Patterns

List the key design patterns used in this project.

## Key Components

### Core Modules
- Add your main modules here

### Data Flow
- Describe how data flows through your application

### Dependencies
- List key external dependencies and their purposes

## Development Principles

- Add your development principles and guidelines here
"""
    
    def _create_testing_guide(self, project_type: str) -> str:
        """Create testing strategy documentation."""
        testing_guides = {
            'python': """# Testing Strategy

## Test Framework
- Use pytest for unit and integration tests
- Use pytest-cov for coverage reporting
- Use pytest-mock for mocking

## Test Organization
- Place tests in `tests/` directory
- Mirror source code structure
- Use descriptive test names

## Test Categories
- **Unit Tests**: Test individual functions/classes
- **Integration Tests**: Test component interactions
- **End-to-End Tests**: Test complete workflows

## Coverage Requirements
- Aim for >90% code coverage
- Focus on critical business logic
- Test both happy paths and error cases
""",
            'javascript': """# Testing Strategy

## Test Framework
- Use Jest for unit testing
- Use Testing Library for component testing
- Use Cypress for E2E testing

## Test Organization
- Place tests adjacent to source files
- Use `.test.js` or `.spec.js` extensions
- Group related tests in describe blocks

## Test Categories
- **Unit Tests**: Test individual functions
- **Component Tests**: Test React components
- **Integration Tests**: Test API interactions
- **E2E Tests**: Test user workflows
""",
            'typescript': """# Testing Strategy

## Test Framework
- Use Jest with TypeScript support
- Use @types/jest for type definitions
- Use ts-jest for TypeScript compilation

## Type Testing
- Test type definitions with tsd
- Use type assertions in tests
- Test generic types with various inputs

## Test Organization
- Use `.test.ts` extensions
- Import types for test data
- Use typed test utilities
"""
        }
        
        return testing_guides.get(project_type, """# Testing Strategy

Add your project-specific testing guidelines here.

## Test Framework
- Specify your testing framework

## Test Organization  
- Describe how tests are organized

## Coverage Requirements
- Define coverage goals and standards
""")
    
    def _create_language_guidelines(self, project_type: str) -> str:
        """Create language-specific guidelines."""
        guidelines = {
            'python': """# Python Specific Guidelines

## Version Requirements
- Minimum Python version: 3.8+
- Use pyproject.toml for project configuration

## Package Structure
- Use proper package initialization
- Follow PEP 420 for namespace packages
- Use entry points for CLI tools

## Error Handling
- Use specific exception types
- Include context in error messages
- Log errors appropriately

## Performance
- Use list comprehensions where appropriate
- Consider generators for large datasets
- Profile performance-critical sections
""",
            'javascript': """# JavaScript Specific Guidelines

## Version Requirements
- Use Node.js LTS version
- Support modern browser versions

## Module System
- Use ES6 modules (import/export)
- Avoid CommonJS where possible
- Use dynamic imports for code splitting

## Async Programming
- Prefer async/await over Promises
- Handle errors with try/catch
- Use Promise.all for concurrent operations

## Browser Compatibility
- Use appropriate polyfills
- Test across target browsers
- Consider bundle size impact
"""
        }
        
        return guidelines.get(project_type, f"# {project_type.title()} Specific Guidelines\n\nAdd language-specific guidelines here.")
    
    def _create_package_management(self, package_manager: str, project_type: str) -> str:
        """Create package management documentation."""
        guides = {
            'uv': """# UV Package Management

## Installation
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Common Commands
- `uv sync` - Install and sync dependencies
- `uv add <package>` - Add new dependency
- `uv remove <package>` - Remove dependency
- `uv run <command>` - Run command in environment
- `uv build` - Build package

## Configuration
- Dependencies defined in `pyproject.toml`
- Lock file: `uv.lock`
- Python version: `.python-version`

## Best Practices
- Pin Python version in `.python-version`
- Use dependency groups for different environments
- Regular `uv sync` to stay updated
""",
            'poetry': """# Poetry Package Management

## Installation
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

## Common Commands
- `poetry install` - Install dependencies
- `poetry add <package>` - Add dependency
- `poetry remove <package>` - Remove dependency  
- `poetry run <command>` - Run in environment
- `poetry build` - Build package

## Configuration
- Dependencies in `pyproject.toml`
- Lock file: `poetry.lock`
- Virtual environment managed automatically

## Best Practices
- Use dependency groups for dev/test
- Commit `poetry.lock` to version control
- Use `poetry shell` for active development
""",
            'npm': """# NPM Package Management

## Common Commands
- `npm install` - Install dependencies
- `npm install <package>` - Add dependency
- `npm uninstall <package>` - Remove dependency
- `npm run <script>` - Run package script
- `npm audit` - Check for vulnerabilities

## Configuration
- Dependencies in `package.json`
- Lock file: `package-lock.json`
- Scripts defined in package.json

## Best Practices
- Use exact versions for critical dependencies
- Regular `npm audit fix` for security
- Use `npm ci` in CI/CD pipelines
"""
        }
        
        return guides.get(package_manager, f"# {package_manager} Package Management\n\nAdd package manager specific guidelines here.")
    
    def _create_claude_notes(self, project_type: str) -> str:
        """Create Claude-specific notes."""
        return f"""# Notes for Claude Code

## Project Context
This is a {project_type} project with Claude Code integration.

## Development Workflow
- Always run tests before making changes
- Use the configured package manager
- Follow the established code style
- Update documentation as needed

## Code Modification Guidelines
- Maintain existing patterns and conventions
- Test changes thoroughly
- Consider backward compatibility
- Update relevant documentation

## File Organization
- Follow the established directory structure
- Place related functionality together
- Use descriptive file and function names
- Keep modules focused and cohesive

## Testing Requirements
- Write tests for new functionality
- Ensure existing tests pass
- Maintain adequate test coverage
- Test both success and error paths
"""

    def ensure_docs_directory_exists(self) -> None:
        """Ensure the docs/claude directory structure exists."""
        self.docs_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories for templates and commands
        (self.docs_dir / "templates").mkdir(exist_ok=True)
        (self.docs_dir / "commands").mkdir(exist_ok=True)