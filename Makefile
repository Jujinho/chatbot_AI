.PHONY: up down logs fmt lint test
up:
	docker compose -f infra/compose.dev.yml up -d --build

down:
	docker compose -f infra/compose.dev.yml down -v --remove-orphans

fmt:
	uv run ruff format ./backend ./ai-core
	uv run isort ./backend ./ai-core

lint:
	uv run ruff check ./backend ./ai-core

test:
	uv run pytest ./backend ./ai-core
