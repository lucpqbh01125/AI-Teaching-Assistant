# Backend Application Layer (`backend/app`)

## Quy ước phân lớp

1. **`routes/`** — Chỉ định nghĩa endpoint, parse request, khai báo `response_model`, inject `current_user` và Service từ `dependencies/services.py`. Không viết truy vấn SQLAlchemy trực tiếp trong route.
2. **`services/`** — Chứa toàn bộ nghiệp vụ, kiểm tra quyền sở hữu (`owner_id` / `user_id`), điều phối nhiều repository, gọi `LLMProvider` hoặc `BackgroundTasks`.
3. **`repositories/`** — Đóng gói truy vấn SQLAlchemy ORM theo các interface trong `repositories/interfaces/`.
4. **`models/`** — Định nghĩa bảng dữ liệu SQLAlchemy (kế thừa `TimestampMixin` dùng UTC). Mọi thay đổi schema phải tạo migration Alembic mới.
5. **`schemas/`** — Pydantic v2 DTOs cho request/response, dùng `EmailStr` và `model_fields_set` cho partial update.
6. **`core/`** — Cấu hình tập trung (`config.py`), ngoại lệ chuẩn (`exceptions.py`), JWT + denylist (`security.py`), và bộ lập lịch nền (`scheduler.py`).

## Quy tắc bắt buộc khi thêm tính năng mới

- Mount các route tĩnh (như `/folders`, `/trash`) **trước** route có tham số động (`/{id}`).
- Mọi thao tác đọc/ghi/xóa dữ liệu cá nhân đều phải xác thực `owner_id == current_user.id`.
- Không dùng `datetime.now()` (local time); luôn dùng `utc_now()` từ `app.utils.time`.
- Mọi tính năng mới phải đi kèm test trong `backend/tests/`.
