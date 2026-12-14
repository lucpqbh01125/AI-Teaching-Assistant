# AI Teaching Assistant

Ứng dụng trợ lý giảng dạy thông minh quản lý tài liệu, lịch giảng dạy, mẫu thông báo, thống kê và trợ lý AI (RAG).

- **Backend:** Python 3.11+ · FastAPI · SQLAlchemy 2 · Alembic · MySQL 8 · Redis 7
- **Frontend:** Vue 3.5 · Vite 7 · Vuetify 3 · Pinia 3 · Vue I18n · Vitest 4

## Chạy nhanh với Docker Compose

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
docker compose up -d --build
```

- **Frontend:** http://localhost:5173
- **Backend Docs:** http://localhost:8000/docs
- **Dừng:** `docker compose down`

## Chạy Local

### Backend

```bash
cd backend
cp .env.example .env
python -m venv .venv
# Windows: .venv\Scripts\activate | Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd frontend
cp .env.example .env
npm ci
npm run dev
```

## Kiểm thử & Build

```bash
# Backend
cd backend && pytest -v

# Frontend
cd frontend && npm run verify
```
