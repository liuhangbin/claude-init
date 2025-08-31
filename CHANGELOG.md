# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Enhanced interactive configuration wizard with project status detection
- Support for compact CLAUDE.md style with @import syntax
- Comprehensive package manager support (uv, poetry, pipenv, conda, pdm, pip for Python)
- JavaScript/TypeScript package manager support (npm, yarn, pnpm, bun)
- Automatic directory creation when target path doesn't exist
- Template and command selection interface in interactive mode
- Version control system selection (git, svn, mercurial)
- Modular documentation structure for compact mode (docs/claude/ directory)
- Command copying functionality with proper file mapping
- Internal command filtering (excludes Add Template Command from user selection)

### Changed
- Completely redesigned CLI workflow to support empty vs existing project detection
- Enhanced ProjectDetector with empty project detection and version control detection
- Improved template registry with project type filtering
- Updated CLAUDE.md generation to support both normal and compact styles

### Fixed
- Command file copying issue with template ID to filename mapping
- Missing dependencies and import issues
- File path resolution for template copying

## [0.1.0] - 2025-08-31

### Added
- Initial release of Claude Init
- Support for Python, JavaScript, TypeScript, Rust, Go, and Java projects
- Interactive CLI with project type detection
- CLAUDE.md template generation
- VS Code integration with settings.json and tasks.json
- Code style configuration support
- Pre-commit hooks support
- Community template collection system
- Template registry with metadata tracking
- `/add_template` command for adding community templates
- Automatic template categorization and metadata extraction
- README template documentation generation

### Features
- **Project Type Detection**: Automatic detection based on file patterns
- **Template Management**: Curated collection of community-contributed templates
- **Configuration Generation**: Complete Claude Code setup generation
- **Community Integration**: Easy template sharing and collection
- **Multi-language Support**: Support for major programming languages
- **CLI Interface**: User-friendly command-line interface
- **Documentation**: Comprehensive project documentation and guides
