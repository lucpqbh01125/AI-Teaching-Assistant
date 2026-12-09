# AI Teaching Assistant

Nền tảng trợ lý giảng dạy thông minh hỗ trợ giảng viên quản lý tài liệu học thuật, lịch giảng dạy, mẫu thông báo, thống kê hoạt động và hỏi đáp trợ lý AI dựa trên ngữ cảnh tài liệu & lịch học (RAG).

---

## Tổng quan công nghệ

| Tầng | Công nghệ chính |
|---|---|
| **Backend** | Python 3.11+, FastAPI, SQLAlchemy 2, Alembic, MySQL 8.0, Redis 7, APScheduler, HTTPX |
| **AI & Tài liệu** | `LLMProvider` đa nền tảng (Gemini API / OpenAI-compatible / Ollama / Fallback), trích xuất nội dung PDF, DOCX, PPTX, TXT |
| **Frontend** | Vue 3, Vite 6, Pinia, Vue Router 4, Vue I18n (VI/EN), Vuetify 3 (tree-shaken), Lucide Icons, Chart.js 4, Schedule-X 2 |
| **Kiểm thử** | `pytest` + `httpx` (Backend), `Vitest` + `@vue/test-utils` (Frontend) |
| **Hạ tầng** | Docker Compose, Nginx reverse proxy & SPA cache control |

---

## Cấu trúc thư mục

```text
AI-Teaching-Assistant/
├── docs/
│   ├── ARCHITECTURE.md        # Kiến trúc hệ thống, bảo mật, AI/RAG, scheduler
│   ├── API_SPEC.md            # Hợp đồng API chuẩn giữa Backend & Frontend
│   └── DESIGN_SYSTEM.md       # Hệ màu Warm Academic (Light/Dark), typography 16px, component rules
├── backend/
│   ├── alembic/               # Database migrations (Alembic)
│   ├── app/                   # Mã nguồn FastAPI (routes, services, repositories, models, schemas, core)
│   ├── tests/                 # Bộ kiểm thử pytest (unit, integration, security/IDOR)
│   ├── uploads/               # Thư mục lưu tệp tải lên (không commit lên git)
│   ├── .env.example           # Mẫu biến môi trường Backend
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/                   # Mã nguồn Vue 3 (assets, api, modules, stores, router, views)
│   ├── tests/                 # Bộ kiểm thử Vitest
│   ├── .env.example           # Mẫu biến môi trường Frontend
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── docker-compose.yml         # Chạy trọn bộ MySQL + Redis + Backend + Frontend
├── ngrok.yml.example          # Mẫu cấu hình ngrok (không lưu token thật)
└── README.md
```

---

## Chạy nhanh bằng Docker Compose (Khuyên dùng)

### 1. Chuẩn bị biến môi trường

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

Chỉnh sửa `backend/.env` để cấu hình `SECRET_KEY`, `INTERNAL_API_KEY`, và (tùy chọn) `GEMINI_API_KEY` hoặc `OPENAI_API_KEY` để kích hoạt AI Chatbot LLM thật.

### 2. Khởi chạy toàn bộ hệ thống

```bash
docker compose up -d --build
```

### 3. Truy cập

- **Frontend:** [http://localhost:5173](http://localhost:5173) (hoặc [http://localhost:3000](http://localhost:3000))
- **Backend API & Swagger Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **Health Check:** [http://localhost:8000/health](http://localhost:8000/health)

### 4. Dừng hệ thống

```bash
docker compose down
# Thêm -v nếu muốn xóa dữ liệu database volume
```

---

## Chạy phát triển thủ công (Local Development)

### Backend

```bash
cd backend
cp .env.example .env
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Chạy database migration
alembic upgrade head

# Khởi chạy dev server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd frontend
cp .env.example .env
npm ci
npm run dev
```

---

## Kiểm thử & Kiểm tra chất lượng

```bash
# Backend unit & integration tests
cd backend && pytest -v

# Frontend lint, unit tests & production build
cd frontend
npm run lint:check
npm run test
npm run build
```

---

## Tài liệu chi tiết

- [Kiến trúc hệ thống (ARCHITECTURE.md)](./docs/ARCHITECTURE.md)
- [Đặc tả API (API_SPEC.md)](./docs/API_SPEC.md)
- [Hệ thống thiết kế UI (DESIGN_SYSTEM.md)](./docs/DESIGN_SYSTEM.md)
- [Hướng dẫn Backend](./backend/README.md)
- [Hướng dẫn Frontend](./frontend/README.md)
