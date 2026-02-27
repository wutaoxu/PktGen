.PHONY: help install install-dev test test-unit test-integration test-performance coverage format check lint clean venv setup all

PYTHON := python3
VENV_DIR := venv
VENV_BIN := $(VENV_DIR)/bin

help:
	@echo "Available targets:"
	@echo "  setup        - Setup development environment"
	@echo "  install      - Install production dependencies"
	@echo "  install-dev  - Install development dependencies"
	@echo "  test         - Run all tests"
	@echo "  test-unit    - Run unit tests only"
	@echo "  test-integration - Run integration tests only"
	@echo "  test-performance - Run performance tests"
	@echo "  coverage     - Generate coverage report"
	@echo "  format       - Format code with black and isort"
	@echo "  check        - Run all static checks"
	@echo "  lint         - Run linters (flake8, pylint)"
	@echo "  type-check   - Run type checker (mypy)"
	@echo "  security     - Run security checker (bandit)"
	@echo "  clean        - Clean build artifacts"
	@echo "  venv         - Create virtual environment"

venv:
	$(PYTHON) -m venv $(VENV_DIR)
	$(VENV_BIN)/pip install --upgrade pip setuptools wheel

setup: venv install-dev
	@echo "Development environment setup complete!"
	@echo "Activate with: source $(VENV_DIR)/bin/activate"

install:
	$(VENV_BIN)/pip install -r requirements.txt

install-dev: install
	$(VENV_BIN)/pip install -r requirements-dev.txt

test:
	$(VENV_BIN)/pytest src/tests/ -v

test-unit:
	$(VENV_BIN)/pytest src/tests/ -v -m unit

test-integration:
	$(VENV_BIN)/pytest src/tests/ -v -m integration

test-performance:
	$(VENV_BIN)/pytest src/tests/ -v -m performance --benchmark-only

coverage:
	$(VENV_BIN)/pytest src/tests/ --cov=src --cov-report=html --cov-report=term-missing
	@echo "Coverage report generated in htmlcov/"

format:
	$(VENV_BIN)/black src/
	$(VENV_BIN)/isort src/

check: format-check lint type-check security
	@echo "All checks passed!"

format-check:
	$(VENV_BIN)/black --check src/
	$(VENV_BIN)/isort --check-only src/

lint:
	$(VENV_BIN)/flake8 src/
	$(VENV_BIN)/pylint src/

type-check:
	$(VENV_BIN)/mypy src/

security:
	$(VENV_BIN)/bandit -r src/ -f json -o bandit-report.json || true
	$(VENV_BIN)/bandit -r src/

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf src/__pycache__/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true
	find . -type f -name "bandit-report.json" -delete 2>/dev/null || true

all: clean setup check test coverage
	@echo "Build complete!"
