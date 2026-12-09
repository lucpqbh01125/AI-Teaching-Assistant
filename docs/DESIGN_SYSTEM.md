# Hệ Thống Thiết Kế UI (Design System) — Warm Academic

> Tài liệu chuẩn hóa thẩm mỹ, màu sắc, kiểu chữ, kích thước và cấu trúc thành phần cho Frontend của AI Teaching Assistant.

---

## 1. Triết lý thị giác

- **Warm Academic / Modern EdTech:** Giao diện sáng sủa, ấm nhẹ và dịu mắt cho giảng viên làm việc thời gian dài; loại bỏ cảm giác lạnh lẽo của bảng màu xanh mặc định và loại bỏ hoàn toàn kiểu nút 3D dày cộm (Duolingo/Foxgo).
- **Tỷ lệ màu 60–30–10:**
  - **60% Nền trung tính ấm:** Giảm chói màn hình, phân tách rõ giữa nền trang và bề mặt card.
  - **30% Bề mặt & Chữ mực sâu:** Card trắng sạch với viền `1px` sắc nét, chữ tương phản cao đạt chuẩn WCAG AA (`>= 4.5:1`).
  - **10% Màu nhấn có chủ đích:** **Deep Teal** cho hành động chính & điều hướng active; **Warm Amber** cho điểm nhấn học thuật, cảnh báo nhẹ và trợ lý AI.
- **Một hệ kích thước duy nhất:** Chuẩn hóa tuyệt đối `html { font-size: 16px }` (`1rem = 16px`) trên toàn bộ ứng dụng, tương thích 100% với Vuetify 3, Schedule-X và CSS media queries.

---

## 2. Hệ màu (Color Tokens — Light & Dark Mode)

### Light Mode (`[data-theme="light"]` — mặc định)

| Nhóm | CSS Variable | Hex | Ứng dụng |
|---|---|---|---|
| **Background** | `--color-bg` | `#F8F7F4` | Nền tổng thể toàn trang |
| **Surface** | `--color-surface` | `#FFFFFF` | Card, Modal, Sidebar, Header |
| **Surface Subtle** | `--color-surface-subtle` | `#F2F0EB` | Input nền nhẹ, table header, hover nền |
| **Surface Muted** | `--color-surface-muted` | `#E8E5DD` | Chip nền trung tính, divider đậm |
| **Border** | `--color-border` | `#E4E0D8` | Viền card, bảng, input mặc định |
| **Border Strong** | `--color-border-strong` | `#CFC9BC` | Viền hover/active |
| **Heading / Ink** | `--color-heading` | `#142026` | Tiêu đề chính |
| **Text** | `--color-text` | `#24343D` | Văn bản nội dung |
| **Text Secondary** | `--color-text-secondary` | `#52646E` | Nhãn phụ, mô tả |
| **Text Muted** | `--color-text-muted` | `#74858F` | Placeholder, timestamp |
| **Primary (Deep Teal)** | `--color-primary` | `#0F766E` | Nút chính, link, mục menu đang chọn |
| **Primary Hover** | `--color-primary-700` | `#115E59` | Trạng thái hover nút chính |
| **Primary Soft** | `--color-primary-50` | `#F0FDFA` | Nền badge, nền active menu |
| **Accent (Warm Amber)** | `--color-accent` | `#D97706` | Điểm nhấn học thuật, AI badge, highlight |
| **Accent Soft** | `--color-accent-50` | `#FFFBEB` | Nền thẻ nhấn nhẹ |
| **Success** | `--color-success` | `#15803D` | Trạng thái sẵn sàng (`ready`), thành công |
| **Warning** | `--color-warning` | `#B45309` | Đang xử lý (`processing`), cảnh báo |
| **Danger** | `--color-danger` | `#DC2626` | Xóa, lỗi, sự kiện thi/deadline |

### Dark Mode (`[data-theme="dark"]`)

| Nhóm | CSS Variable | Hex |
|---|---|---|
| **Background** | `--color-bg` | `#0B1117` |
| **Surface** | `--color-surface` | `#111922` |
| **Surface Subtle** | `--color-surface-subtle` | `#17222E` |
| **Surface Muted** | `--color-surface-muted` | `#1F2D3B` |
| **Border** | `--color-border` | `#243444` |
| **Border Strong** | `--color-border-strong` | `#33485C` |
| **Heading / Ink** | `--color-heading` | `#F3F6F8` |
| **Text** | `--color-text` | `#DCE4EA` |
| **Text Secondary** | `--color-text-secondary` | `#99AAB8` |
| **Text Muted** | `--color-text-muted` | `#6D8090` |
| **Primary (Bright Teal)** | `--color-primary` | `#14B8A6` |
| **Primary Hover** | `--color-primary-700` | `#0D9488` |
| **Primary Soft** | `--color-primary-50` | `rgba(20, 184, 166, 0.14)` |
| **Accent (Amber)** | `--color-accent` | `#F59E0B` |
| **Accent Soft** | `--color-accent-50` | `rgba(245, 158, 11, 0.15)` |

---

## 3. Kiểu chữ, Khoảng cách & Bo góc (16px Base)

- **Font chữ:** `'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif` (hỗ trợ đầy đủ dấu tiếng Việt mượt mà); chữ số KPI dùng `font-variant-numeric: tabular-nums`.
- **Thang chữ:** `--fs-xs: 0.75rem` (12px), `--fs-sm: 0.875rem` (14px), `--fs-base: 0.9375rem` (15px), `--fs-md: 1rem` (16px), `--fs-lg: 1.125rem` (18px), `--fs-xl: 1.375rem` (22px), `--fs-2xl: 1.75rem` (28px).
- **Bo góc:** `--radius-sm: 0.5rem` (8px), `--radius-md: 0.75rem` (12px), `--radius-lg: 1rem` (16px), `--radius-xl: 1.25rem` (20px), `--radius-pill: 9999px`.
- **Breakpoints chuẩn (Mobile-first):**
  - `sm`: `640px` (`40rem`)
  - `md`: `768px` (`48rem`) — chuyển từ Mobile Bottom Nav sang Desktop Sidebar
  - `lg`: `1024px` (`64rem`)
  - `xl`: `1280px` (`80rem`)

---

## 4. Thang Z-Index Tập Trung

| Token | Giá trị | Thành phần |
|---|---|---|
| `--z-sticky` | `100` | Header, Sticky table header |
| `--z-dropdown` | `190` | Header dropdown, popover menu |
| `--z-sidebar` | `250` | Desktop sidebar & Mobile drawer |
| `--z-bottom-nav` | `260` | Mobile bottom navigation bar |
| `--z-chat` | `1100` | AI ChatBox panel & FAB (`1101`) |
| `--z-overlay` | `2400` | Vuetify Dialog, Confirm Modal, Snackbar Toast |

> **Quy tắc bắt buộc:** ChatBox luôn nằm **dưới** `--z-overlay` để không bao giờ che khuất hộp thoại xác nhận hoặc thông báo hệ thống.

---

## 5. Quy chuẩn Component cốt lõi

- **Buttons (`VButton`):** Thiết kế phẳng sắc nét, viền `1px`, không dùng hiệu ứng đế 3D nhô ra ngoài box; chiều cao chuẩn `xs: 28px`, `sm: 34px`, `md: 40px`, `lg: 46px`; có trạng thái `:focus-visible` ring rõ ràng (`0 0 0 3px var(--color-primary-ring)`).
- **Inputs & Selects (`VInput`, `VSelect`, `VTextarea`):** Đồng bộ chiều cao `40px` (md), viền `1px solid var(--color-border)`, hỗ trợ đầy đủ điều hướng bàn phím và nhãn lỗi thống nhất có icon cảnh báo.
- **Icons:** Dùng bộ icon SVG nội bộ `lucide-vue-next` làm mặc định (đồng bộ stroke `1.85px`, không phụ thuộc Google Fonts CDN).
- **Cards:** Nền `var(--color-surface)`, viền `1px solid var(--color-border)`, đổ bóng rất nhẹ (`--shadow-xs`), nâng nhẹ khi hover trên card tương tác.
