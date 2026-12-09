export const HTTP_TIMEOUT_MS = 20000
export const CHATBOT_HTTP_TIMEOUT_MS = 45000

export const PAGINATION = Object.freeze({
  DEFAULT_SKIP: 0,
  DEFAULT_PAGE: 1,
  DEFAULT_LIMIT: 20,
  MAX_LIMIT: 1000,
  EVENT_LIMIT: 500,
  NOTIFICATION_LIMIT: 20,
  CHATBOT_HISTORY_LIMIT: 50,
})

export const DEFAULT_LIST_LIMIT = PAGINATION.MAX_LIMIT

export const API_ENDPOINTS = Object.freeze({
  AUTH: {
    LOGIN: '/auth/login',
    REGISTER: '/auth/create',
    REFRESH: '/auth/refresh',
    LOGOUT: '/auth/logout',
    CHANGE_PASSWORD: '/auth/change-password',
    CHECK_EMAIL: (email) => `/auth/check-email/${encodeURIComponent(email)}`,
  },
  USERS: {
    ME: '/api/users/me',
  },
  DOCUMENTS: {
    BASE: '/api/documents/',
    UPLOAD: '/api/documents/upload',
    TRASH: '/api/documents/trash',
    BY_ID: (id) => `/api/documents/${encodeURIComponent(id)}`,
    DOWNLOAD: (id) => `/api/documents/${encodeURIComponent(id)}/download`,
    PROCESS: (id) => `/api/documents/${encodeURIComponent(id)}/process`,
    MOVE: (id) => `/api/documents/${encodeURIComponent(id)}/move`,
    RESTORE: (id) => `/api/documents/${encodeURIComponent(id)}/restore`,
  },
  FOLDERS: {
    BASE: '/api/documents/folders/',
    TREE: '/api/documents/folders/tree',
    TRASH: '/api/documents/folders/trash',
    BY_ID: (id) => `/api/documents/folders/${encodeURIComponent(id)}`,
    MOVE: (id) => `/api/documents/folders/${encodeURIComponent(id)}/move`,
    RESTORE: (id) => `/api/documents/folders/${encodeURIComponent(id)}/restore`,
    CONTENTS: '/api/folders/contents',
  },
  TRASH: {
    BULK_HARD_DELETE: '/api/trash/items',
    EMPTY: '/api/trash/empty',
  },
  EVENTS: {
    BASE: '/api/calendar/events',
    BY_ID: (id) => `/api/calendar/events/${encodeURIComponent(id)}`,
    CHECK_OVERLAP: '/api/calendar/events/check-overlap',
  },
  TEMPLATES: {
    BASE: '/api/templates/',
    BY_ID: (id) => `/api/templates/${encodeURIComponent(id)}`,
    PREVIEW: (id) => `/api/templates/${encodeURIComponent(id)}/preview`,
  },
  NOTIFICATIONS: {
    BASE: '/api/notifications/',
    STATS: '/api/notifications/stats',
    MARK_ALL_READ: '/api/notifications/mark-all-read',
    BY_ID: (id) => `/api/notifications/${encodeURIComponent(id)}`,
  },
  STATS: {
    OVERVIEW: '/api/stats/',
    CHART_DATA: '/api/stats/chart-data',
  },
  CHATBOT: {
    HISTORY: '/api/chatbot/history',
    MESSAGES: '/api/chatbot/messages',
  },
  SUPPORT: {
    TICKETS: '/api/support/tickets',
  },
})
