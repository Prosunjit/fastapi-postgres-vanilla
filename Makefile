.PHONY: help install test test-coverage lint format clean docker-build docker-up docker-down docker-logs migrate

# Default target
help:
	@echo "FastAPI PostgreSQL Project - Available Commands:"
	@echo ""
	@echo "Development:"
	@echo "  install         Install dependencies"
	@echo "  test            Run tests"
	@echo "  test-coverage   Run tests with coverage"
	@echo "  lint            Run linting checks"
	@echo "  format          Format code with black and isort"
	@echo "  clean           Clean up Python cache files"
	@echo ""
	@echo "Docker:"
	@echo "  docker-build    Build Docker images"
	@echo "  docker-up       Start services with Docker Compose"
	@echo "  docker-down     Stop services"
	@echo "  docker-logs     View Docker logs"
	@echo ""
	@echo "Database:"
	@echo "  migrate         Apply database migrations"
	@echo ""
	@echo "Utility:"
	@echo "  help            Show this help message"

# Development commands
install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -e ".[dev]"

test:
	pytest

test-coverage:
	pytest --cov=src --cov-report=html --cov-report=term

lint:
	flake8 src/ test/
	mypy src/

format:
	black src/ test/
	isort src/ test/

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -rf .coverage

# Docker commands
docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

docker-restart:
	docker-compose restart

# Database commands
migrate:
	python -c "from src.database import db_manager; db_manager.apply_migrations()"

# Combined commands
dev-setup: install-dev
	@echo "Development environment setup complete!"

start: docker-up
	@echo "Application started! Access at http://localhost:8000"

stop: docker-down
	@echo "Application stopped!"

restart: docker-down docker-up
	@echo "Application restarted!"

# Production commands
prod-build:
	docker build -f docker/Dockerfile -t fastapi-app .

prod-run:
	docker run -p 8000:8000 \
		-e DATABASE_URL=$$DATABASE_URL \
		-e ENVIRONMENT=production \
		fastapi-app 