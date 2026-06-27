.PHONY: install sync playground run lint

install:
	uv sync

sync:
	uv sync

playground:
	uv run adk web app

run:
	uv run uvicorn app.fast_api_app:get_fast_api_app --host 127.0.0.1 --port 8080 --factory

lint:
	uv run ruff check .
