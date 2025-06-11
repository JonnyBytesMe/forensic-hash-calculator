.PHONY: clean test lint format check build install uninstall

# Python version
PYTHON := python3
PIP := pip3

# Project name
PROJECT := forensic_hash_calculator

# Directories
SRC_DIR := $(PROJECT)
TEST_DIR := tests
BUILD_DIR := build
DIST_DIR := dist

# Files
REQUIREMENTS := requirements.txt
SETUP_PY := setup.py

# Commands
PYTEST := pytest
FLAKE8 := flake8
BLACK := black
ISORT := isort
MYPY := mypy
BANDIT := bandit
SAFETY := safety
TOX := tox

# Default target
all: clean test lint format check build

# Clean build artifacts
clean:
	rm -rf $(BUILD_DIR) $(DIST_DIR) *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.pyd" -delete
	find . -type f -name ".coverage" -delete
	find . -type d -name "*.egg" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
	find . -type d -name "htmlcov" -exec rm -rf {} +

# Run tests
test:
	$(PYTEST) $(TEST_DIR) -v --cov=$(PROJECT) --cov-report=xml

# Run linters
lint:
	$(FLAKE8) $(SRC_DIR) $(TEST_DIR)
	$(MYPY) $(SRC_DIR)
	$(BANDIT) -c pyproject.toml -r $(SRC_DIR)
	$(SAFETY) check --full-report

# Format code
format:
	$(BLACK) $(SRC_DIR) $(TEST_DIR)
	$(ISORT) $(SRC_DIR) $(TEST_DIR)

# Check code style
check:
	$(BLACK) --check $(SRC_DIR) $(TEST_DIR)
	$(ISORT) --check-only $(SRC_DIR) $(TEST_DIR)

# Build package
build:
	$(PYTHON) $(SETUP_PY) sdist bdist_wheel

# Install package
install:
	$(PIP) install -e .

# Uninstall package
uninstall:
	$(PIP) uninstall -y $(PROJECT)

# Run tox
tox:
	$(TOX)

# Run pre-commit hooks
pre-commit:
	pre-commit run --all-files

# Create virtual environment
venv:
	$(PYTHON) -m venv venv
	. venv/bin/activate && $(PIP) install -r $(REQUIREMENTS)

# Update dependencies
update-deps:
	$(PIP) install --upgrade -r $(REQUIREMENTS)

# Run all checks
check-all: clean test lint format check

# Help
help:
	@echo "Available targets:"
	@echo "  all            - Run all targets"
	@echo "  clean          - Remove build artifacts"
	@echo "  test           - Run tests"
	@echo "  lint           - Run linters"
	@echo "  format         - Format code"
	@echo "  check          - Check code style"
	@echo "  build          - Build package"
	@echo "  install        - Install package"
	@echo "  uninstall      - Uninstall package"
	@echo "  tox            - Run tox"
	@echo "  pre-commit     - Run pre-commit hooks"
	@echo "  venv           - Create virtual environment"
	@echo "  update-deps    - Update dependencies"
	@echo "  check-all      - Run all checks"
	@echo "  help           - Show this help message" 