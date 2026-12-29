.PHONY: setup data train api test frontend
setup:
	python3 -m venv .venv
	. .venv/bin/activate && pip install -r backend/requirements.txt

data:
	. .venv/bin/activate && python backend/scripts/download_dataset.py
train:
	. .venv/bin/activate && python backend/scripts/train.py
api:
	cd backend && ../.venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
test:
	. .venv/bin/activate && PYTHONPATH=backend pytest backend/tests -q
frontend:
	cd frontend && npm run dev
