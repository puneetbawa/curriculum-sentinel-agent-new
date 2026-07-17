.PHONY: install run test lint format docker

install:
	pip install -e ".[dev]"

run:
	uvicorn app.main:app --reload

test:
	pytest -q --cov=app

lint:
	ruff check .

format:
	ruff format .

docker:
	docker compose up --build
