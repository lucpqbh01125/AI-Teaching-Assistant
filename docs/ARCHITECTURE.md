# Kiến Trúc Hệ Thống — AI Teaching Assistant

## 1. Kiến trúc tổng thể

Hệ thống theo mô hình **Client–Server phân lớp (Layered Architecture)** gồm 4 thành phần chính:

1. **Frontend SPA (Vue 3 + Vite):** Giao diện web đa ngôn ngữ (VI/EN), hỗ trợ Light/Dark mode, sử dụng Design System Warm Academic (chuẩn `1rem = 16px`), Pinia quản lý trạng thái, và Axios client tự động đính kèm Bearer JWT + refresh token.
2. **Backend API (FastAPI):** Tách bạch 4 lớp `Routes -> Services -> Repositories -> SQLAlchemy Models`, sử dụng Dependency Injection qua `app/dependencies/services.py` và xử lý lỗi tập trung tại `app/core/exceptions.py`.
3. **Database & Cache:** MySQL 8.0 quản lý schema qua **Alembic**; Redis 7 dùng cho caching, rate limiting cơ bản và danh sách thu hồi JWT (token denylist khi logout/refresh).
4. **Background Workers & AI Engine:**
   - **Document Processor:** Trích xuất text từ PDF/DOCX/PPTX/TXT bằng `BackgroundTasks` và cập nhật trạng thái `uploaded -> processing -> ready | failed`.
   - **LLMProvider & RAG:** Gọi Gemini API hoặc OpenAI-compatible API (hoặc Ollama local) qua `httpx.AsyncClient` bất đồng bộ; tự động gom ngữ cảnh từ các tài liệu `ready` và lịch giảng dạy sắp tới của chính người dùng.
   - **APScheduler:** Quét định kỳ (mặc định 60 giây) để kích hoạt thông báo nhắc lịch (`Event Reminder`) và xuất bản các thông báo `GENERAL` đã đến lịch (`PENDING -> SENT`).

---

## 2. Mô hình Bảo mật & Phân quyền

- **Production Guard:** Biến `ENVIRONMENT` (`development` | `staging` | `production`) quyết định kiểm tra bảo mật lúc khởi động (`validate_security()`). Khi `ENVIRONMENT=production`, ứng dụng bắt buộc từ chối khởi động nếu `SECRET_KEY` hoặc `INTERNAL_API_KEY` vẫn là giá trị mặc định.
- **JWT + Refresh Token + Revocation:**
  - Access token ngắn hạn (`ACCESS_TOKEN_EXPIRE_MINUTES`, mặc định 30 phút), mang `jti` và `type="access"`.
  - Refresh token dài hạn (`REFRESH_TOKEN_EXPIRE_DAYS`, mặc định 7 ngày), mang `jti` và `type="refresh"`.
  - Khi đăng xuất (`/auth/logout`), `jti` được ghi vào Redis denylist tới khi hết hạn.
- **Chống IDOR (Ownership Isolation):**
  - Mọi tài nguyên thuộc người dùng (`Document`, `Folder`, `Event`, `Notification`, `Message`, `Template`, `SupportTicket`) đều gắn khóa ngoại `owner_id` / `user_id` và bắt buộc kiểm tra quyền sở hữu ở tầng Service/Repository.
  - Endpoint nội bộ (`/reminder/*`, `/info/clear-cache/*`) kiểm tra `X-Internal-API-Key` bằng `hmac.compare_digest`. Với `/reminder/*`, nếu caller dùng User JWT thì chỉ được phép xử lý dữ liệu của chính mình.
- **Bảo mật tải tệp:**
  - Kiểm tra đồng thời phần mở rộng, MIME/magic-bytes (PDF, ZIP-based Office DOCX/PPTX/XLSX, ảnh PNG/JPEG/WEBP, TXT) và giới hạn dung lượng theo luồng đọc chunk.
  - Lưu `file_path` dạng **đường dẫn tương đối** so với `UPLOAD_DIR`; luôn kiểm tra chuẩn hóa đường dẫn (`resolve()`) nằm trong `UPLOAD_DIR` trước khi đọc hoặc xóa tệp.

---

## 3. Chiến lược Dữ liệu & Thùng rác (Soft Delete)

- **Chuẩn thời gian:** Mọi cột thời gian lưu theo **UTC** (so sánh và chuyển đổi nhất quán ở tầng dịch vụ; Frontend hiển thị theo múi giờ người dùng).
- **Xóa mềm / Xóa cứng đệ quy cho Thư mục (`Folder`):**
  - Khi xóa mềm một thư mục, toàn bộ thư mục con đệ quy và tài liệu thuộc các thư mục đó cùng được đánh dấu `is_deleted=True` với cùng thời điểm xóa để không sinh dữ liệu mồ côi.
  - Khi xóa cứng một thư mục, hệ thống thu thập toàn bộ đường dẫn tệp vật lý của mọi tài liệu thuộc cây thư mục con, xóa DB trong transaction rồi dọn sạch toàn bộ tệp vật lý tương ứng (không rò rỉ file trên đĩa).
  - Khi khôi phục (`restore`), hệ thống kiểm tra thư mục đích đang hoạt động và chống trùng tên; nếu thư mục cha đã bị xóa thì tự động khôi phục về thư mục gốc (`parent_id=None` / `folder_id=None`) hoặc theo thư mục đích người dùng chọn.

---

## 4. Kiến trúc Frontend

```text
frontend/src/
├── api/                 # Axios API adapters tách theo domain
├── assets/
│   ├── base/            # Design System tokens (colors.css, colors.js, base.css, responsive.css)
│   └── styles/          # Styles dùng chung (Vuetify/Schedule-X theme bridges)
├── composables/         # Hooks dùng chung (theme, notifications, UI helpers)
├── constants/           # API routes, enums, event types
├── http/                # Axios instance, JWT interceptor, refresh/401 handler
├── locales/             # Bản dịch i18n (en.js, vi.js)
├── modules/             # Business logic composables tách theo trang
├── plugins/             # Vuetify (tree-shaken), i18n, staleChunkReload
├── router/              # Vue Router + Auth guards
├── services/            # Storage, Toast, Confirm dialog services
├── stores/              # Pinia stores (auth, chatbot, notification, layout, theme)
├── utils/               # Date, file, error, validator utilities
└── views/
    ├── components/      # UI Primitives đồng bộ (AppButton, AppInput, AppSelect, AppDialog...)
    ├── layouts/         # AuthLayout, DashboardLayout
    ├── pages/           # Trang cấp route (Dashboard, Documents, Calendar, Templates, Chart, Trash, Settings, HelpCenter, Auth)
    └── sections/        # Thành phần phân vùng của từng trang & ChatBox
```

- **Root `<v-app>`:** Toàn bộ ứng dụng nằm trong `<v-app>` để Vuetify overlays, theme Light/Dark và accessibility vận hành đúng chuẩn.
- **Z-index phân tầng cố định:** Sidebar/Header (`100–200`) < Mobile Drawer (`300`) < ChatBox (`1100–1101`) < Vuetify Dialog/Confirm/Snackbar (`2400`).
