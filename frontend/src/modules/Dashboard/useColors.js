/**
 * Maps activity types, statuses, and priorities to Vuetify theme semantic colors
 * defined in `VUETIFY_THEME_COLORS` (primary, secondary, success, warning, error, info).
 */
const TYPE_COLORS = Object.freeze({
  PDF: 'error',
  DOC: 'primary',
  DOCX: 'primary',
  TXT: 'grey-darken-1',
  XLS: 'success',
  XLSX: 'success',
  CSV: 'success',
  PPT: 'warning',
  PPTX: 'warning',
  JPG: 'secondary',
  JPEG: 'secondary',
  PNG: 'secondary',
  GIF: 'secondary',
  SVG: 'secondary',
  ZIP: 'grey-darken-1',
  RAR: 'grey-darken-1',
  '7Z': 'grey-darken-1',
  JS: 'warning',
  TS: 'primary',
  CSS: 'info',
  HTML: 'warning',
  MEETING: 'secondary',
  SYSTEM: 'info',
  MESSAGE: 'success',
  DEADLINE: 'error',
})

const STATUS_COLORS = Object.freeze({
  UPLOAD: 'primary',
  READY: 'success',
  RESTORE: 'success',
  IN_PROGRESS: 'warning',
  DELETE: 'grey-darken-1',
})

const PRIORITY_COLORS = Object.freeze({
  HIGH: 'error',
  MEDIUM: 'warning',
  LOW: 'success',
})

export function useColors() {
  const getTypeColor = (type) => TYPE_COLORS[type] || 'grey-darken-1'
  const getStatusColor = (status) => STATUS_COLORS[status] || 'grey-darken-1'
  const getPriorityColor = (priority) => PRIORITY_COLORS[priority] || 'grey-darken-1'

  return {
    getTypeColor,
    getStatusColor,
    getPriorityColor,
  }
}
