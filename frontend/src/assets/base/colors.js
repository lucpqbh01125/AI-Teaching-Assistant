/**
 * Unified Design System color tokens for JavaScript consumers
 * (Vuetify theme, Chart.js, calendar event palette, notification avatars, and icon props).
 * Mirrors `src/assets/base/colors.css` — single source of truth.
 */

export const BASE_COLORS = Object.freeze({
  white: '#ffffff',

  slate50: '#f8fafc',
  slate100: '#f1f5f9',
  slate200: '#e2e8f0',
  slate300: '#cbd5e1',
  slate400: '#94a3b8',
  slate500: '#64748b',
  slate600: '#475569',
  slate700: '#334155',
  slate800: '#1e293b',
  slate900: '#0f172a',

  primary: '#2563eb',
  primary50: '#eff6ff',
  primary100: '#dbeafe',
  primary200: '#bfdbfe',
  primary300: '#93c5fd',
  primary400: '#60a5fa',
  primary500: '#3b82f6',
  primary600: '#2563eb',
  primary700: '#1d4ed8',
  primary800: '#1e40af',

  accent50: '#eef2ff',
  accent200: '#c7d2fe',
  accent500: '#6366f1',
  accent600: '#4f46e5',

  success: '#10b981',
  success50: '#ecfdf5',
  success200: '#a7f3d0',
  success500: '#10b981',
  success700: '#047857',

  warning: '#f59e0b',
  warning50: '#fffbeb',
  warning200: '#fde68a',
  warning500: '#f59e0b',
  warning700: '#b45309',

  danger: '#ef4444',
  danger50: '#fef2f2',
  danger200: '#fecaca',
  danger400: '#f87171',
  danger500: '#ef4444',
  danger600: '#dc2626',
  danger700: '#b91c1c',

  cyan600: '#0891b2',
  violet600: '#7c3aed',

  primaryAlpha15: 'rgba(37, 99, 235, 0.15)',
  slateAlpha12: 'rgba(15, 23, 42, 0.12)',
})

/**
 * Curated calendar event palette derived from the core brand & semantic hues.
 * Every color is calibrated for crisp legibility with white text.
 */
export const EVENT_COLORS = Object.freeze({
  default: BASE_COLORS.primary600,
  byType: Object.freeze({
    meeting: BASE_COLORS.primary600,
    presentation: BASE_COLORS.accent600,
    exam: BASE_COLORS.danger600,
    report: BASE_COLORS.violet600,
    activity: BASE_COLORS.success500,
    workshop: BASE_COLORS.cyan600,
    class: BASE_COLORS.accent500,
    deadline: BASE_COLORS.danger500,
    personal: BASE_COLORS.primary500,
    lecture: BASE_COLORS.primary700,
    assignment: BASE_COLORS.warning700,
    seminar: BASE_COLORS.slate700,
    conference: BASE_COLORS.cyan600,
    training: BASE_COLORS.success700,
    holiday: BASE_COLORS.violet600,
    reminder: BASE_COLORS.warning500,
    other: BASE_COLORS.slate600,
  }),
  presets: Object.freeze([
    BASE_COLORS.primary600,
    BASE_COLORS.accent600,
    BASE_COLORS.success500,
    BASE_COLORS.warning500,
    BASE_COLORS.danger500,
    BASE_COLORS.cyan600,
    BASE_COLORS.violet600,
    BASE_COLORS.slate600,
  ]),
})

export const NOTIFICATION_COLORS = Object.freeze({
  eventRead: BASE_COLORS.primary300,
  event: BASE_COLORS.primary600,
  respond: BASE_COLORS.success500,
  general: BASE_COLORS.warning500,
  fallback: BASE_COLORS.slate400,
})

export const CHART_COLORS = Object.freeze({
  eventsOccurred: BASE_COLORS.primary600,
  eventsUpcoming: BASE_COLORS.primary300,
  responseSeries: Object.freeze([
    BASE_COLORS.primary600,
    BASE_COLORS.warning500,
    BASE_COLORS.success500,
  ]),
  responseSeriesHover: Object.freeze([
    BASE_COLORS.primary700,
    BASE_COLORS.warning700,
    BASE_COLORS.success700,
  ]),
  documentsUploaded: BASE_COLORS.primary500,
  documentsReady: BASE_COLORS.success500,
  documentsDeleted: BASE_COLORS.danger500,
  uploadLine: BASE_COLORS.primary600,
  uploadFill: BASE_COLORS.primaryAlpha15,
  uploadPointHover: BASE_COLORS.primary700,
  tooltipBg: BASE_COLORS.slate900,
  tooltipText: BASE_COLORS.white,
  tooltipBorder: BASE_COLORS.slate700,
  gridLine: BASE_COLORS.slate200,
  gridLineSoft: BASE_COLORS.slate100,
  tickText: BASE_COLORS.slate500,
  arcBorder: BASE_COLORS.white,
})

export const VUETIFY_THEME_COLORS = Object.freeze({
  primary: BASE_COLORS.primary600,
  secondary: BASE_COLORS.accent600,
  success: BASE_COLORS.success500,
  warning: BASE_COLORS.warning500,
  error: BASE_COLORS.danger500,
  info: BASE_COLORS.primary500,
  background: BASE_COLORS.slate50,
  surface: BASE_COLORS.white,
})
