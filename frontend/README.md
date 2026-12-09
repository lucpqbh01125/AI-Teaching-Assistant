# AI Teaching Assistant — Frontend (Vue 3 + Vite)

## Công nghệ & Thiết kế

- **Core:** Vue 3 (`<script setup>`), Vite 6, Pinia, Vue Router 4, Vue I18n (VI/EN).
- **UI & Theme:** Design System **Warm Academic** (nền ấm `#F8F7F4`, Deep Teal `#0F766E`, Warm Amber `#D97706`, hỗ trợ đầy đủ **Dark Mode**), chuẩn kích thước `1rem = 16px`, Vuetify 3 với tree-shaking (`vite-plugin-vuetify`) nằm trong `<v-app>`, và bộ icon SVG nội bộ `lucide-vue-next`.
- **Trực quan hóa:** Chart.js 4 (`vue-chartjs`) + Schedule-X 2 (cấu hình native `calendars` & reactive locale).
- **Kiểm thử:** Vitest + `@vue/test-utils`.

## Cấu trúc thư mục

```text
frontend/
├── src/
│   ├── api/               # Axios API modules khớp docs/API_SPEC.md
│   ├── assets/base/       # Design tokens (colors.css, colors.js, base.css, responsive.css)
│   ├── composables/       # Shared hooks (theme, notifications, UI)
│   ├── constants/         # API endpoints, enums, event types
│   ├── http/              # Axios client, auth interceptor, token refresh
│   ├── locales/           # Đa ngôn ngữ (vi.js, en.js)
│   ├── modules/           # Business composables theo từng màn hình
│   ├── plugins/           # Vuetify, i18n, staleChunkReload
│   ├── router/            # Routes & Auth guards
│   ├── services/          # Storage, Toast, Confirm dialog
│   ├── stores/            # Pinia stores (auth, chatbot, notification, layout, theme)
│   ├── utils/             # Helpers (date, file, error, jwt, payload)
│   └── views/
│       ├── components/    # Shared UI primitives (VButton, VInput, VSelect, VDialog, VIcon...)
│       ├── layouts/       # AuthLayout, DashboardLayout
│       ├── pages/         # Dashboard, Documents, Calendar, Templates, Chart, Trash, Settings, HelpCenter, Auth
│       └── sections/      # Các phân vùng giao diện & ChatBox
├── tests/                 # Unit & Component tests (Vitest)
├── nginx.conf             # Production Nginx config (proxy + cache + security headers)
├── Dockerfile
└── package.json
```

## Lệnh phát triển & Kiểm thử

```bash
cd frontend
cp .env.example .env
npm ci

npm run dev          # Chạy dev server (http://localhost:5173)
npm run lint:check   # Kiểm tra ESLint + Oxlint (không sửa file)
npm run lint         # Tự động sửa lỗi lint
npm run test         # Chạy bộ test Vitest
npm run build        # Build production ra dist/
```

Xem chi tiết quy chuẩn giao diện tại [`../docs/DESIGN_SYSTEM.md`](../docs/DESIGN_SYSTEM.md).
