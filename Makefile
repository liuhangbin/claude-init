# Makefile for claude-init development

.PHONY: help install install-dev test test-coverage lint format type-check clean build upload docs

# Default target
help:
	@echo "Available commands:"
	@echo "  install      Install package in development mode"
	@echo "  install-dev  Install development dependencies"
	@echo "  test         Run tests"
	@echo "  test-cov     Run tests with coverage"
	@echo "  lint         Run linting checks"
	@echo "  format       Format code with black and isort"
	@echo "  type-check   Run type checking with mypy"
	@echo "  clean        Clean build artifacts"
	@echo "  build        Build package"
	@echo "  upload       Upload package to PyPI"
	@echo "  docs         Build documentation"

# Installation
install:
	pip install -e .

install-dev:
	pip install -r requirements-dev.txt
	pip install -e .

# Testing
test:
	pytest tests/

test-cov:
	pytest --cov=claude_init --cov-report=html --cov-report=term tests/

# Code quality
lint:
	flake8 claude_init/ tests/
	mypy claude_init/

format:
	black claude_init/ tests/
	isort claude_init/ tests/

type-check:
	mypy claude_init/

# Build and upload
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

build: clean
	python -m build

upload: build
	twine upload dist/*

# Documentation
docs:
	cd docs && make html

# Pre-commit setup
setup-pre-commit:
	pre-commit install
	pre-commit install --hook-type commit-msg

# Run all checks
check-all: lint type-check test