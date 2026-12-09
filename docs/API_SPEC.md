# Đặc Tả API (API Specification)

- **Base URL (local):** `http://localhost:8000`
- **Swagger UI:** `/docs` | **OpenAPI JSON:** `/openapi.json`
- **Xác thực:** `Authorization: Bearer <access_token>` (trừ `/health`, `/auth/login`, `/auth/create`, `/auth/refresh`)
- **Định dạng thời gian:** ISO 8601 UTC (`2026-12-08T12:00:00Z`)
- **Định dạng lỗi thống nhất:**
  ```json
  {
    "detail": "Mô tả lỗi rõ ràng",
    "code": "ERROR_CODE"
  }
  ```

---

## 1. Hệ thống & Sức khỏe

| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| `GET` | `/` | Public | Thông tin dịch vụ cơ bản |
| `GET` | `/health` | Public | Kiểm tra kết nối thực tế tới MySQL & Redis (`200` healthy / `503` degraded) |
| `GET` | `/info/server-time` | Public | Giờ server UTC (có cache Redis 30s) |
| `DELETE` | `/info/clear-cache/{key}` | Internal Key | Xóa cache key cụ thể (yêu cầu `X-Internal-API-Key`) |

---

## 2. Xác thực & Hồ sơ người dùng (`/auth`, `/api/users`)

| Method | Endpoint | Auth | Mô tả |
|---|---|---|---|
| `POST` | `/auth/create` | Public | Đăng ký tài khoản mới (`name`, `email`, `password` >= 8 ký tự) |
| `POST` | `/auth/login` | Public | Đăng nhập (`OAuth2PasswordRequestForm`), trả `access_token`, `refresh_token`, `token_type` |
| `POST` | `/auth/refresh` | Public | Đổi `refresh_token` lấy cặp token mới |
| `POST` | `/auth/logout` | Bearer | Thu hồi access token hiện tại (và refresh token tùy chọn) vào Redis denylist |
| `PUT` | `/auth/change-password` | Bearer | Đổi mật khẩu (`current_password`, `new_password`) |
| `GET` | `/api/users/me` | Bearer | Lấy hồ sơ hiện tại (bao gồm `role`, `phone`, `department`, `institution`, `bio`, `preferences`) |
| `PUT` | `/api/users/me` | Bearer | Cập nhật hồ sơ & tùy chọn thông báo/giao diện (`preferences`) |

---

## 3. Tài liệu, Thư mục & Thùng rác (`/api/documents`, `/api/folders`, `/api/trash`)

> **Lưu ý routing:** `folders.router` luôn được mount trước `documents.router` để `/api/documents/folders` không bị `/{document_id}` chặn nhầm.

| Method | Endpoint | Mô tả |
|---|---|---|
| `GET` | `/api/folders/contents` | Danh sách thư mục + tệp theo `folder_id` (null = root), `sort_by`, `filter_by`, `search` |
| `GET` | `/api/documents/folders/` | Danh sách thư mục của user |
| `GET` | `/api/documents/folders/tree` | Cây thư mục đầy đủ đang hoạt động |
| `POST` | `/api/documents/folders/` | Tạo thư mục mới (hỗ trợ `parent_id` lồng nhau) |
| `PUT` | `/api/documents/folders/{folder_id}` | Đổi tên / cập nhật thư mục |
| `POST` | `/api/documents/folders/{folder_id}/move` | Di chuyển thư mục sang `parent_id` khác (kiểm tra chống vòng lặp) |
| `DELETE` | `/api/documents/folders/{folder_id}` | Xóa mềm (`hard_delete=false`, đệ quy) hoặc xóa cứng (`hard_delete=true`, gồm cả item trong Trash) |
| `GET` | `/api/documents/folders/trash` | Danh sách thư mục trong thùng rác |
| `POST` | `/api/documents/folders/{folder_id}/restore` | Khôi phục thư mục & cây con (kiểm tra trùng tên & thư mục cha) |
| `GET` | `/api/documents/` | Danh sách tài liệu (hỗ trợ `folder_id`, `sort_by`, `filter_by`, `search`, `skip`, `limit`) |
| `POST` | `/api/documents/upload` | Tải tệp lên (`multipart/form-data`, hỗ trợ PDF, DOCX, PPTX, XLSX, TXT, PNG, JPG) + tùy chọn tự động trích xuất text |
| `GET` | `/api/documents/{document_id}` | Chi tiết tài liệu |
| `PUT` | `/api/documents/{document_id}` | Đổi tên / đổi `folder_id` (hỗ trợ `folder_id: null` để đưa về gốc) |
| `POST` | `/api/documents/{document_id}/move` | Di chuyển tài liệu sang thư mục đích |
| `POST` | `/api/documents/{document_id}/process` | Kích hoạt trích xuất text chạy nền (`processing -> ready / failed`) |
| `GET` | `/api/documents/{document_id}/download` | Tải tệp gốc xuống |
| `DELETE` | `/api/documents/{document_id}` | Xóa mềm hoặc xóa cứng (cho phép hard-delete ngay cả khi đang ở Trash) |
| `GET` | `/api/documents/trash` | Danh sách tài liệu trong thùng rác |
| `POST` | `/api/documents/{document_id}/restore` | Khôi phục tài liệu |
| `DELETE` | `/api/trash/items` | Xóa vĩnh viễn hàng loạt (`items: [{id, type}]`), trả chi tiết `successfully_deleted`, `failed_to_delete`, `failed_items` |
| `DELETE` | `/api/trash/empty` | Dọn sạch toàn bộ thùng rác của user |

---

## 4. Lịch & Sự kiện (`/api/calendar/events`)

| Method | Endpoint | Mô tả |
|---|---|---|
| `GET` | `/api/calendar/events` | Danh sách sự kiện (lọc `start_date`, `end_date`, `event_type` case-insensitive, `skip`, `limit` tối đa 500) |
| `GET` | `/api/calendar/events/today` | Sự kiện trong ngày |
| `GET` | `/api/calendar/events/{event_id}` | Chi tiết sự kiện |
| `POST` | `/api/calendar/events` | Tạo sự kiện mới (`title`, `start_time`, `end_time`, `description?`, `event_type`, `is_all_day`, `color?`) |
| `POST` | `/api/calendar/events/check-overlap` | Kiểm tra trùng lịch trước khi lưu |
| `PUT` | `/api/calendar/events/{event_id}` | Cập nhật sự kiện (hỗ trợ partial update an toàn, tự reset `reminded=False` nếu đổi giờ) |
| `DELETE` | `/api/calendar/events/{event_id}` | Xóa sự kiện |

---

## 5. Mẫu nội dung giảng dạy (`/api/templates`)

| Method | Endpoint | Mô tả |
|---|---|---|
| `GET` | `/api/templates/` | Danh sách mẫu theo `category`, `search`, sắp xếp theo `updated_at DESC` |
| `GET` | `/api/templates/{template_id}` | Chi tiết mẫu |
| `POST` | `/api/templates/` | Tạo mẫu mới (tự động trích xuất danh sách biến `{{var}}` từ `content`) |
| `PUT` | `/api/templates/{template_id}` | Cập nhật mẫu |
| `DELETE` | `/api/templates/{template_id}` | Xóa mẫu |
| `POST` | `/api/templates/{template_id}/preview` | Render mẫu với từ điển `variables` gửi lên |

---

## 6. Thông báo, Nhắc lịch & Hỗ trợ (`/api/notifications`, `/reminder`, `/api/support`)

| Method | Endpoint | Mô tả |
|---|---|---|
| `GET` | `/api/notifications/` | Danh sách thông báo đang hiển thị của user |
| `GET` | `/api/notifications/stats` | Thống kê `total`, `unread_count`, `by_type`, `responded_count`, `pending_respond_count` |
| `POST` | `/api/notifications/` | Tạo thông báo (kiểm tra `event_id` thuộc quyền sở hữu của user) |
| `PUT` | `/api/notifications/{notification_id}` | Cập nhật trạng thái đọc / phản hồi hợp lệ theo loại thông báo |
| `POST` | `/api/notifications/mark-all-read` | Đánh dấu tất cả thông báo là đã đọc |
| `DELETE` | `/api/notifications/{notification_id}` | Xóa thông báo |
| `POST` | `/reminder/process` | Quét sự kiện sắp diễn ra (Internal Key hoặc self-only JWT) |
| `POST` | `/api/support/tickets` | Gửi yêu cầu hỗ trợ từ trang Help Center (lưu DB thực tế) |
| `GET` | `/api/support/tickets` | Xem lịch sử yêu cầu hỗ trợ của user |

---

## 7. Thống kê & Trợ lý AI (`/api/stats`, `/api/chatbot`)

| Method | Endpoint | Mô tả |
|---|---|---|
| `GET` | `/api/stats/` | Tổng quan KPI Dashboard (`total_documents`, `ready_documents`, `document_growth`, `upcoming_events`, `unread_notifications`) |
| `GET` | `/api/stats/chart-data` | Dữ liệu biểu đồ cho `chart_type`: `documents`, `events`, `activity` theo `period` (`week` / `month`) |
| `GET` | `/api/chatbot/history` | Lịch sử trò chuyện của **chính user** (sắp xếp ổn định `created_at ASC, id ASC`) |
| `POST` | `/api/chatbot/messages` | Gửi câu hỏi tới AI Assistant (tự động nối ngữ cảnh tài liệu `ready` + lịch sắp tới), trả lời dạng Markdown + danh sách nguồn tài liệu tham chiếu |
| `DELETE` | `/api/chatbot/history` | Xóa lịch sử trò chuyện của chính user |
