# Zenstri Backend

FastAPI backend for the Firebase MVP.

## Local setup

```bash
cd Backend
python -m venv .venv
. .venv/Scripts/activate
python -m pip install -e ".[dev]"
cp .env.example .env
uvicorn zenstri_api.main:app --reload --port 8080
```

## Tests

```bash
cd Backend
pytest -v
```

## Deploy

```bash
gcloud run deploy zenstri-api --source Backend --region us-central1 --allow-unauthenticated
```
