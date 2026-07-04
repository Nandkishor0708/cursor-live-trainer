.PHONY: install dev test lint format typecheck run init-db docker-up docker-down

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

test:
	pytest -v

test-cov:
	pytest -v --cov=cursor_live_trainer --cov-report=term-missing

lint:
	ruff check src tests

format:
	black src tests

typecheck:
	mypy src/cursor_live_trainer

run:
	uvicorn cursor_live_trainer.main:app --reload --host 0.0.0.0 --port 8000

init-db:
	python scripts/init_db.py

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down
