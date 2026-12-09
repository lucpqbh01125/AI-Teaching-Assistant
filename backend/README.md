# AI Teaching Assistant — Backend (FastAPI)

## Kiến trúc mã nguồn

```text
backend/
├── alembic/                 # Database migrations (Alembic)
├── alembic.ini
├── app/
│   ├── main.py              # FastAPI app, lifespan (DB/Redis/APScheduler/HTTPX), CORS, routers
│   ├── cache/               # Redis client (lazy reconnect) & bounded fallback cache
│   ├── core/                # Config, constants, security (JWT/refresh/denylist), exceptions, scheduler
│   ├── database/            # SQLAlchemy engine & session factory
│   ├── dependencies/        # Auth deps (get_current_user, internal key) & service DI
│   ├── models/              # SQLAlchemy ORM models (UTC timestamps, owner_id isolation)
│   ├── repositories/        # Data access layer + abstract interfaces
│   ├── routes/              # API routers (auth, documents, folders, trash, calendar, templates, notifications, stats, chatbot, support, reminder, info)
│   ├── schemas/             # Pydantic v2 request/response schemas
│   ├── services/            # Business logic, LLMProvider (Gemini/OpenAI/Ollama), document text extractor
│   └── utils/               # Safe file handling (MIME/magic-byte check, streaming size limit, relative paths), time utils
├── tests/                   # Unit, Integration & Security/IDOR tests (pytest)
├── uploads/                 # Thư mục lưu tệp tải lên (ignored by git)
├── .env.example
├── Dockerfile
└── requirements.txt
```

## Cài đặt & Chạy Local

```bash
cd backend
cp .env.example .env
python -m venv .venv
# Windows: .venv\Scripts\activate | Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

# Khởi tạo / cập nhật schema DB
alembic upgrade head

# Chạy dev server (hot reload)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Chạy Kiểm thử (pytest)

```bash
cd backend
pytest -v
```

Bộ kiểm thử chạy độc lập với SQLite in-memory và mocked LLMProvider, không yêu cầu MySQL/Redis chạy trước.

## Biến môi trường quan trọng

Xem đầy đủ tại [`.env.example`](./.env.example). Đặc biệt lưu ý khi deploy production:
- Đặt `ENVIRONMENT=production`.
- Bắt buộc đặt `SECRET_KEY` (>= 32 ký tự ngẫu nhiên) và `INTERNAL_API_KEY` mạnh; ứng dụng sẽ từ chối khởi động nếu để giá trị mặc định.
- Cấu hình `GEMINI_API_KEY` hoặc `OPENAI_API_KEY` (+ `OPENAI_BASE_URL` nếu dùng Ollama/LM Studio) để kích hoạt AI Chatbot thật.
