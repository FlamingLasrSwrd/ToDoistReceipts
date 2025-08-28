.PHONY: help install test lint format clean build docker-build docker-run docker-dev

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install dependencies
	pip install -r requirements.txt
	pip install -e .

install-dev: ## Install development dependencies
	pip install -r requirements.txt
	pip install -e .
	pip install pytest pytest-cov flake8 black mypy

test: ## Run tests
	python -m pytest test_basic.py -v

test-cov: ## Run tests with coverage
	python -m pytest test_basic.py --cov=. --cov-report=html --cov-report=term

lint: ## Run linting
	flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics

format: ## Format code with black
	black .

clean: ## Clean build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf __pycache__/
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	find . -type f -name "*.pyc" -delete

build: ## Build package
	python -m build

docker-build: ## Build Docker image
	docker build -t ToDoistReceipts .

docker-run: ## Run Docker container
	docker run --rm -e TODOIST_API_TOKEN=$(TODOIST_API_TOKEN) ToDoistReceipts

docker-dev: ## Run development Docker container
	docker-compose --profile dev up -d

docker-stop: ## Stop development Docker container
	docker-compose --profile dev down

run: ## Run the application
	python printTodaysTasks.py

check: ## Run all checks (lint, test, format)
	make lint
	make test
	make format

release: ## Create a new release (requires version argument)
	@if [ -z "$(version)" ]; then echo "Usage: make release version=X.Y.Z"; exit 1; fi
	git tag v$(version)
	git push origin v$(version)
