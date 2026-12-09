export const ACCEPTED_DOCUMENT_EXTENSIONS = '.pdf,.docx,.pptx,.xlsx,.txt,.png,.jpg,.jpeg,.webp'

export const DOCUMENT_UI_LIMITS = Object.freeze({
  MAX_TOP_FOLDERS: 4,
  MAX_RECENT_FILES: 4,
  MAX_RECENT_ACTIVITIES: 5,
  TRUNCATE_FILENAME_LENGTH: 20,
  PREVIEW_REVOKE_DELAY_MS: 60000,
})

export const UI_TIMING = Object.freeze({
  EMAIL_CHECK_DEBOUNCE_MS: 500,
  AUTH_PANEL_SWITCH_MS: 350,
  DASHBOARD_REVEAL_MS: 200,
  CHART_REFRESH_MS: 100,
  TOAST_DEFAULT_MS: 3500,
  TOAST_SUCCESS_MS: 3000,
  TOAST_WARNING_MS: 4000,
  TOAST_ERROR_MS: 4500,
})

export const ACTIVITY_STATUS = Object.freeze({
  UPLOAD: 'UPLOAD',
  READY: 'READY',
  RESTORE: 'RESTORE',
  IN_PROGRESS: 'IN_PROGRESS',
  DELETE: 'DELETE',
})

export const ACTIVITY_PRIORITY = Object.freeze({
  HIGH: 'HIGH',
  MEDIUM: 'MEDIUM',
  LOW: 'LOW',
})

export const APP_DOM_EVENTS = Object.freeze({
  AUTH_UNAUTHORIZED: 'auth:unauthorized',
  AUTH_TOKEN_REFRESHED: 'auth:token-refreshed',
  DOCUMENT_DELETED: 'document-deleted',
  DOCUMENT_RESTORED: 'document-restored',
  EVENTS_UPDATED: 'events-updated',
})
