.PHONY: setup seed api web test docker

setup:
	python -m venv .venv
	.venv/bin/pip install -r requirements.txt
	cd apps/web && npm install

seed:
	cd apps/api && ../../.venv/bin/python -m app.seed

api:
	cd apps/api && ../../.venv/bin/uvicorn app.main:app --reload --port 8000

web:
	cd apps/web && npm run dev

test:
	cd apps/api && ../../.venv/bin/pytest -q

docker:
	docker compose up --build
