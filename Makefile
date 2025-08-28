.PHONY: install dev test lint typecheck format clean run

install:
	poetry install

dev:
	poetry install --with dev

test:
	poetry run pytest tests/ -v

test-cov:
	poetry run pytest tests/ --cov=src --cov-report=html --cov-report=term

lint:
	poetry run ruff check src/ tests/

typecheck:
	poetry run mypy src/

format:
	poetry run black src/ tests/
	poetry run ruff check --fix src/ tests/

clean:
	find . -type d -name "__pycache__" -delete
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf .ruff_cache
	rm -rf htmlcov

run:
	poetry run uvicorn src.tiktok_api_connector.app:app --reload --host 0.0.0.0 --port 8000

deploy-production:
	./deploy/deploy.sh production $(SERVER_IP)

setup-server:
	./deploy/server-setup.sh $(SERVER_IP)