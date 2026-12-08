export const HTTP_TIMEOUT_MS = 15000

export const PAGINATION = Object.freeze({
  DEFAULT_SKIP: 0,
  DEFAULT_PAGE: 1,
  DEFAULT_LIMIT: 20,
  MAX_LIMIT: 1000,
  NOTIFICATION_LIMIT: 10,
  CHATBOT_HISTORY_LIMIT: 50,
})

export const DEFAULT_LIST_LIMIT = PAGINATION.MAX_LIMIT

export const API_ENDPOINTS = Object.freeze({
  AUTH: {
    LOGIN: '/auth/login',
    REGISTER: '/auth/create',
    CHECK_EMAIL: (email) => `/auth/check-email/${encodeURIComponent(email)}`,
  },
  USERS: {
    ME: '/api/users/me',
  },
  DOCUMENTS: {
    BASE: '/api/documents/',
    UPLOAD: '/api/documents/upload',
    TRASH: '/api/documents/trash',
    BY_ID: (id) => `/api/documents/${id}`,
    DOWNLOAD: (id) => `/api/documents/${id}/download`,
    RESTORE: (id) => `/api/documents/${id}/restore`,
  },
  FOLDERS: {
    BASE: '/api/documents/folders/',
    TRASH: '/api/documents/folders/trash',
    BY_ID: (id) => `/api/documents/folders/${id}`,
    RESTORE: (id) => `/api/documents/folders/${id}/restore`,
    CONTENTS: '/api/folders/contents',
  },
  TRASH: {
    BULK_HARD_DELETE: '/api/trash/items',
  },
  EVENTS: {
    BASE: '/api/calendar/events',
    BY_ID: (id) => `/api/calendar/events/${id}`,
  },
  NOTIFICATIONS: {
    BASE: '/api/notifications/',
    STATS: '/api/notifications/stats',
    BY_ID: (id) => `/api/notifications/${id}`,
  },
  STATS: {
    OVERVIEW: '/api/stats/',
  },
  CHATBOT: {
    HISTORY: '/api/chatbot/history',
    MESSAGES: '/api/chatbot/messages',
  },
})
