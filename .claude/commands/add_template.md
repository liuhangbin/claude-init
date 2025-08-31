# Add Template Command

This command helps you add community templates to the Claude Init template collection by analyzing downloaded template files and their source URLs.

## Usage

```
/add_template <file_path> <source_url> [author] [license] [description]
```

### Parameters:
- `<file_path>` - Local path to the downloaded template file
- `<source_url>` - Original source URL (GitHub, Gist, etc.)
- `[author]` - Optional: Template author (auto-extracted from URL if not provided)
- `[license]` - Optional: License information (defaults to "Unknown")
- `[description]` - Optional: Custom description (auto-generated if not provided)

### Examples:
```
/add_template /Users/user/downloads/example.md https://github.com/user/repo/blob/main/CLAUDE.md
/add_template /path/to/command.md https://gist.github.com/user/123456 "John Doe" "MIT" "Custom command for project automation"
```

## Instructions:

You are a template processor for the Claude Init project. When this command is invoked:

### 1. Read and Analyze Template File
- Read the content from the provided file path
- Analyze the content to determine template type:
  - **claude_md**: CLAUDE.md files or development guidelines
  - **command**: Claude command templates (usually contain instructions or steps)
  - **config**: Configuration files (JSON, YAML, TOML)
  - **mixed**: Files containing multiple types of content

### 2. Extract Metadata from Source URL
- Parse the source URL to extract:
  - **Author**: GitHub username or organization name
  - **Repository/Project name**: For context
  - **Platform**: GitHub, Gist, etc.
- Use provided author parameter if specified, otherwise extract from URL

### 3. Auto-Detect Project Types
Analyze content for language/framework indicators:
- **Python**: python, pip, pytest, django, flask, .py, requirements.txt, pyproject.toml
- **JavaScript**: javascript, npm, node, jest, react, .js, package.json
- **TypeScript**: typescript, tsc, .ts, .tsx, tsconfig
- **Go**: golang, go build, .go, go.mod
- **Rust**: rust, cargo, .rs, cargo.toml
- **Java**: java, maven, gradle, .java, pom.xml
- **Generic**: If no specific indicators found

### 4. Generate Template Description
If no description provided, create one based on:
- Template type and detected features
- Key technologies mentioned in content
- Primary purpose (development guidelines, automation, etc.)

### 5. Categorize and Save Template
Determine category based on template type:
- **claude_md**: Complete CLAUDE.md files → `claude_init/templates/claude_md/`
- **command**: Claude commands → `claude_init/templates/commands/`
- **config**: Configuration files → `claude_init/templates/styles/`
- **mixed**: Mixed content → `claude_init/templates/community/`

### 6. Generate Template ID and Filename
- Create unique template ID: `{clean_name}_{author_hash}`
- Choose appropriate file extension based on content type
- Save to category directory with descriptive filename

### 7. Update Registry and Documentation
- Add entry to `claude_init/templates/registry.json` with metadata:
  - name, author, license, description
  - category, template_type, project_types
  - source_url, version, created_date, tags
- Update README.md templates section with new entry

### 8. Provide Summary
After processing, provide a summary including:
- Template type and category
- Detected project types and key features
- File location and template ID
- Generated description and tags

## Template Processing Rules:

### File Naming:
- Use descriptive names based on content and author
- Replace spaces and special characters with hyphens
- Include author identifier to avoid conflicts

### Tag Generation:
Generate relevant tags based on:
- Detected technologies and frameworks
- Template purpose (testing, deployment, automation, etc.)
- Development practices mentioned
- Tool integrations

### Quality Checks:
- Verify file content is not malicious
- Ensure template provides value to Claude Code users
- Check for completeness and clarity of instructions
- Validate that URLs are accessible and legitimate

### Error Handling:
- Handle missing files gracefully
- Provide clear error messages for invalid URLs
- Skip processing if content appears malicious
- Offer suggestions for fixing common issues

## Output Format:

After successful processing, display:

```
✅ Template Added Successfully!

📂 Category: {category}
🏷️  Template ID: {template_id}
📄 File: {file_path}
🔗 Source: {source_url}
👤 Author: {author}
📝 Description: {description}
🏗️  Project Types: {project_types}
🏷️  Tags: {tags}

Template has been added to the Claude Init collection and documentation updated.
```

This command streamlines the process of adding community-contributed templates to the Claude Init project while maintaining consistency and quality standards.