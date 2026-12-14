# AI Teaching Assistant — Backend

**Stack:** Python 3.11+ · FastAPI · SQLAlchemy 2 · Alembic · MySQL 8 · Redis 7 · Pytest

## Cài đặt & Chạy

```bash
cp .env.example .env
python -m venv .venv
# Windows: .venv\Scripts\activate | Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Kiểm thử

```bash
pytest -v
```

> Production yêu cầu đặt `ENVIRONMENT=production`, `SECRET_KEY` (>= 32 ký tự), `INTERNAL_API_KEY`, và (tùy chọn) `GEMINI_API_KEY` / `OPENAI_API_KEY`.
