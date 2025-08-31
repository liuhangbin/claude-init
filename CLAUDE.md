# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Claude Init is a Python CLI tool that automatically configures Claude Code setups for any project. It detects project types (Python, JS/TS, Go, Rust, Java) and generates appropriate CLAUDE.md files, VS Code settings, and development configurations. The project also maintains a curated collection of community-contributed Claude templates and commands.

## Core Architecture

### Enhanced Workflow Pipeline
1. **ProjectDetector** (`detector.py`): 
   - Detects empty vs existing projects
   - Identifies project type (Python, JS/TS, Go, etc.)
   - Detects existing version control and package managers
   
2. **InteractiveConfig** (`interactive_config.py`):
   - Manages complete user interaction workflow
   - Handles empty vs existing project flows
   - Provides package manager and style selection
   
3. **CompactClaudeGenerator** (`compact_generator.py`):
   - Generates modular CLAUDE.md with @import syntax
   - Creates docs/claude/ directory structure
   - Supports language-specific documentation modules
   
4. **ConfigGenerator** (`generator.py`): Creates standard CLAUDE.md and VS Code configuration files
5. **TemplateProcessor** (`template_processor.py`): Manages community template collection and categorization
6. **AddTemplateProcessor** (`add_template_processor.py`): Handles the `/add_template` command workflow

### Template System
- **Registry**: `templates/registry.json` contains metadata for all templates (author, license, tags, project types)
- **Categories**: Templates organized into `claude_md/`, `commands/`, `styles/`, `vscode/` directories
- **Auto-categorization**: Content analysis determines template type and appropriate project types
- **Community Integration**: Templates sourced from GitHub repos/gists with automatic metadata extraction

## Development Commands

- **Setup**: `make install-dev` (installs dev dependencies + editable package)
- **Run single test**: `pytest tests/test_detector.py::TestProjectDetector::test_python_detection -v`
- **All quality checks**: `make check-all` (lint + type-check + test)
- **Format code**: `make format` (black + isort)
- **Build package**: `make build`
- **Test interactive flow**: `python -m claude_init.cli --dry-run /tmp/test-project`

## Usage Examples

### Interactive Setup
```bash
claude-init                    # Current directory
claude-init /path/to/project   # Specific directory
```

### Non-Interactive with Options
```bash
claude-init --type python --package-manager uv --style compact
claude-init --non-interactive --dry-run
```

### Package Manager Support
- **Python**: uv, poetry, pipenv, conda, pdm, pip
- **JavaScript/TypeScript**: npm, yarn, pnpm, bun
- **Rust**: cargo
- **Go**: go mod
- **Java**: maven, gradle, sbt

## Code Style Guidelines

- Follow PEP 8 style guidelines
- Use type hints for all functions and methods
- Maximum line length: 88 characters (Black default)
- Use docstrings for all public functions and classes
- Organize imports: standard library, third-party, local imports

## Project Structure

```
claude_init/
├── claude_init/          # Main package
│   ├── __init__.py      # Package initialization
│   ├── cli.py           # Command-line interface
│   ├── detector.py      # Project type detection
│   ├── generator.py     # Configuration generation
│   ├── config.py        # Configuration management
│   ├── utils.py         # Utility functions
│   ├── template_processor.py    # Template processing
│   ├── add_template_processor.py # Add template command
│   └── templates/       # Template collection
│       ├── claude_md/   # CLAUDE.md templates
│       ├── commands/    # Claude command templates
│       ├── styles/      # Code style configurations
│       ├── vscode/      # VS Code settings
│       ├── community/   # Community contributions
│       ├── official/    # Official templates
│       ├── examples/    # Example configurations
│       └── registry.json # Template metadata
├── tests/               # Test suite
├── .claude/            # Claude-specific configuration
│   └── commands/       # Custom Claude commands
└── docs/               # Documentation
```

## Template Management Workflow

### Adding New Templates via `/add_template` Command
The `/add_template` command automates the entire template addition process:

1. **Content Analysis**: Determines if template is a CLAUDE.md file, Claude command, or configuration
2. **Metadata Extraction**: Extracts author, project types, and technologies from source URL and content
3. **Auto-categorization**: Places template in appropriate directory (`claude_md/`, `commands/`, `styles/`)
4. **Registry Update**: Adds entry to `templates/registry.json` with full metadata
5. **Documentation Sync**: Updates README.md templates section automatically

**Usage**: `/add_template <file_path> <source_url> [author] [license] [description]`

### Template Processing Logic
- **Project Type Detection**: Scans content for language indicators (python, typescript, go, rust, etc.)
- **Template Type Classification**: Uses content patterns to distinguish between CLAUDE.md files vs commands
- **Unique ID Generation**: Creates collision-free template identifiers using content + author hash
- **Tag Generation**: Automatically generates relevant tags based on detected technologies and features

## Key Implementation Patterns

### Project Detection Strategy
ProjectDetector uses file presence patterns rather than parsing file contents:
- **Python**: Looks for `requirements.txt`, `pyproject.toml`, `setup.py`, `.py` files
- **JavaScript/TypeScript**: Checks for `package.json`, `.js/.ts` files, `tsconfig.json`
- **Go**: Detects `go.mod`, `.go` files
- **Rust**: Finds `Cargo.toml`, `.rs` files

### Template Registry Structure
The `templates/registry.json` follows this schema:
- **Unique Keys**: `{template_name}_{author_hash}` format prevents collisions
- **Metadata Fields**: name, author, license, description, category, template_type, project_types, source_url, tags
- **Auto-generated**: created_date, version fields for tracking

### File Organization Principles
- **Separation of Concerns**: Detection logic separated from generation logic
- **Template Isolation**: Each template category has its own directory
- **Metadata Centralization**: Single registry.json file manages all template metadata
- **Plugin Architecture**: New template processors can extend existing functionality

## Testing Strategy

Key test patterns for this project:
- **Mock file systems**: Use `pytest.mock` for file operations in detector tests
- **Template validation**: Test template categorization logic with sample content
- **CLI integration**: Test full workflow from project detection to file generation
- **Registry consistency**: Validate registry.json structure and uniqueness constraints

## Notes for Claude Code Development

### Working with Templates
- **Always update registry**: When adding templates, ensure `templates/registry.json` is updated with complete metadata
- **Use existing processors**: Leverage `TemplateProcessor` and `AddTemplateProcessor` rather than manually handling template operations
- **Test template categorization**: New templates should be tested for correct auto-categorization logic
- **Validate source URLs**: Ensure community template URLs are accessible and point to legitimate sources

### Code Modifications
- **Run quality checks**: Always run `make check-all` before committing changes
- **Follow detection patterns**: When extending project type detection, use file presence patterns (not content parsing)
- **Maintain registry schema**: Don't modify registry.json structure without updating corresponding classes
- **Test CLI workflow**: Verify end-to-end CLI functionality when making changes to detector or generator modules
- **Update CHANGELOG**: Document all changes in `CHANGELOG.md` following Keep a Changelog format
- **Version management**: Update version numbers in both `__init__.py` and `pyproject.toml` for releases