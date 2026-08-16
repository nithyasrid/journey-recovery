up:
	docker compose up --build

down:
	docker compose down

reset:
	docker compose down -v

test:
	docker compose run --rm api pytest -q

demo:
	python scripts/run_demo.py

lint:
	ruff check .
