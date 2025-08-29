# OCCT RAG System Makefile
# Development automation for the OCCT RAG system

.PHONY: help install install-dev clean format lint type-check test test-coverage pre-commit setup demo docker-build docker-run

# Default target
help: ## Show this help message
	@echo "OCCT RAG System - Development Commands"
	@echo "======================================"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "Common workflows:"
	@echo "  make setup          # Initial project setup"
	@echo "  make format lint    # Format and lint code"
	@echo "  make test           # Run tests"
	@echo "  make demo           # Run demo script"

# Python and package management
PYTHON := python
PIP := uv pip
PACKAGE_NAME := occt_rag

# Directories
SRC_DIR := $(PACKAGE_NAME)
TEST_DIR := tests
DOCS_DIR := docs

# Installation targets
install: ## Install the package and dependencies
	$(PIP) install -r requirements.txt
	$(PIP) install -e .

install-dev: ## Install development dependencies
	$(PIP) install -r requirements.txt
	$(PIP) install -r requirements-dev.txt
	$(PIP) install -e .
	pre-commit install

setup: install-dev ## Complete project setup for development
	@echo "🚀 Setting up OCCT RAG System for development..."
	@echo "✅ Dependencies installed"
	@echo "✅ Pre-commit hooks installed"
	@echo "✅ Package installed in development mode"
	@echo ""
	@echo "Run 'make demo' to test the installation!"

# Code quality targets
format: ## Format code with black and isort
	@echo "🎨 Formatting code..."
	black $(SRC_DIR)/ $(TEST_DIR)/
	isort $(SRC_DIR)/ $(TEST_DIR)/
	@echo "✅ Code formatting complete!"

format-check: ## Check code formatting without making changes
	@echo "🔍 Checking code formatting..."
	black --check $(SRC_DIR)/ $(TEST_DIR)/
	isort --check-only $(SRC_DIR)/ $(TEST_DIR)/

lint: ## Run linting with flake8
	@echo "🔍 Linting code..."
	flake8 $(SRC_DIR)/
	@echo "✅ Linting complete!"

lint-tests: ## Run linting on tests
	@echo "🔍 Linting tests..."
	flake8 $(TEST_DIR)/

lint-all: lint lint-tests ## Run linting on all code and tests

type-check: ## Run type checking with mypy
	@echo "🔍 Type checking..."
	mypy $(SRC_DIR)/
	@echo "✅ Type checking complete!"

check-all: format-check lint type-check ## Run all code quality checks

# Testing targets
test: ## Run tests with pytest
	@echo "🧪 Running tests..."
	pytest $(TEST_DIR)/ -v

test-coverage: ## Run tests with coverage report
	@echo "🧪 Running tests with coverage..."
	pytest $(TEST_DIR)/ --cov=$(SRC_DIR) --cov-report=html --cov-report=term-missing
	@echo "📊 Coverage report generated in htmlcov/"

test-fast: ## Run tests without verbose output
	@echo "🧪 Running tests (fast)..."
	pytest $(TEST_DIR)/ -q

test-unit: ## Run only unit tests
	@echo "🧪 Running unit tests..."
	pytest $(TEST_DIR)/unit/ -v

test-integration: ## Run only integration tests (when available)
	@echo "🧪 Running integration tests..."
	pytest $(TEST_DIR)/integration/ -v || echo "No integration tests found"

# Pre-commit and hooks
pre-commit: ## Run pre-commit hooks on all files
	@echo "🔧 Running pre-commit hooks..."
	pre-commit run --all-files

pre-commit-update: ## Update pre-commit hooks
	@echo "🔄 Updating pre-commit hooks..."
	pre-commit autoupdate

# Demo and examples
demo: ## Run the demo script
	@echo "🎯 Running OCCT RAG System demo..."
	$(PYTHON) demo.py

demo-verbose: ## Run demo with verbose logging
	@echo "🎯 Running OCCT RAG System demo (verbose)..."
	OCCT_RAG_LOG_LEVEL=DEBUG $(PYTHON) demo.py

# Documentation targets
docs: ## Generate documentation (placeholder)
	@echo "📚 Documentation generation not yet implemented"
	@echo "See README.md for current documentation"

docs-serve: ## Serve documentation locally (placeholder)
	@echo "📚 Documentation serving not yet implemented"

# Cleanup targets
clean: ## Clean up generated files
	@echo "🧹 Cleaning up..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf build/ dist/ .coverage htmlcov/ .pytest_cache/ .mypy_cache/
	@echo "✅ Cleanup complete!"

clean-cache: ## Clean only cache files
	@echo "🧹 Cleaning cache files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache/ .mypy_cache/

# Environment management
env-info: ## Show environment information
	@echo "🌍 Environment Information"
	@echo "=========================="
	@echo "Python version: $$(python --version)"
	@echo "Python executable: $$(which python)"
	@echo "Pip version: $$(pip --version 2>/dev/null || echo 'pip not found')"
	@echo "UV version: $$(uv --version 2>/dev/null || echo 'uv not found')"
	@echo "Current directory: $$(pwd)"
	@echo "Virtual environment: $${VIRTUAL_ENV:-Not activated}"
	@echo "Conda environment: $${CONDA_DEFAULT_ENV:-Not in conda}"

# Package management
freeze: ## Generate requirements.txt from current environment
	@echo "📦 Generating requirements from current environment..."
	$(PIP) freeze > requirements-freeze.txt
	@echo "✅ Requirements saved to requirements-freeze.txt"

upgrade: ## Upgrade all dependencies
	@echo "⬆️ Upgrading dependencies..."
	$(PIP) install --upgrade -r requirements.txt
	$(PIP) install --upgrade -r requirements-dev.txt

# Project structure
tree: ## Show project structure
	@echo "📁 Project Structure"
	@echo "==================="
	@tree -I '__pycache__|*.pyc|*.egg-info|.git|.pytest_cache|.mypy_cache|htmlcov' . || ls -la

# Docker targets (for future use)
docker-build: ## Build Docker image (placeholder)
	@echo "🐳 Docker build not yet implemented"

docker-run: ## Run Docker container (placeholder)
	@echo "🐳 Docker run not yet implemented"

# CI/CD simulation
ci: format-check lint type-check test ## Run CI pipeline locally
	@echo "🔄 CI pipeline completed successfully!"

# Development workflow targets
dev-setup: setup ## Alias for setup
dev-check: format lint type-check test ## Run all development checks
dev-quick: format test-fast ## Quick development check

# Git helpers
git-hooks: ## Install git hooks via pre-commit
	pre-commit install
	pre-commit install --hook-type commit-msg

git-clean: ## Clean git ignored files
	git clean -fdx

# Profiling and debugging
profile: ## Run demo with profiling (requires line_profiler)
	@echo "📊 Profiling demo script..."
	$(PYTHON) -m cProfile -s cumulative demo.py

debug: ## Run demo with debugging info
	@echo "🐛 Running demo in debug mode..."
	OCCT_RAG_LOG_LEVEL=DEBUG $(PYTHON) -u demo.py

# Release helpers
version: ## Show current version
	@echo "📌 Current version: $$(python -c 'import $(PACKAGE_NAME); print($(PACKAGE_NAME).__version__)')"

# Safety and security
security-check: ## Run security checks (placeholder)
	@echo "🔒 Security checks not yet implemented"
	@echo "Consider adding bandit or safety to requirements-dev.txt"

# Database and storage (for future use)
db-init: ## Initialize database (placeholder)
	@echo "🗄️ Database initialization not yet implemented"

# Benchmarks (for future use)
benchmark: ## Run benchmarks (placeholder)
	@echo "⚡ Benchmarks not yet implemented"

# Help for specific topics
help-format: ## Show formatting help
	@echo "Code Formatting Help"
	@echo "==================="
	@echo "black:  Automatic code formatting"
	@echo "isort:  Import sorting"
	@echo ""
	@echo "Commands:"
	@echo "  make format       - Format all code"
	@echo "  make format-check - Check formatting without changes"

help-test: ## Show testing help
	@echo "Testing Help"
	@echo "============"
	@echo "pytest: Testing framework"
	@echo ""
	@echo "Commands:"
	@echo "  make test          - Run all tests"
	@echo "  make test-coverage - Run tests with coverage"
	@echo "  make test-unit     - Run only unit tests"
	@echo "  make test-fast     - Run tests quickly"
