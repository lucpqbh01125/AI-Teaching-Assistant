/**
 * Unified Warm Academic Design System color tokens for JS consumers
 * (Vuetify Light/Dark themes, Chart.js, Schedule-X calendars, notifications, icons).
 */

export const BASE_COLORS = Object.freeze({
  white: '#ffffff',

  slate50: '#f8f7f4',
  slate100: '#f2f0eb',
  slate200: '#e4e0d8',
  slate300: '#cfc9bc',
  slate400: '#939ea5',
  slate500: '#6b7a84',
  slate600: '#52646e',
  slate700: '#33444e',
  slate800: '#24343d',
  slate900: '#142026',

  primary: '#0f766e',
  primary50: '#f0fdfa',
  primary100: '#ccfbf1',
  primary200: '#99f6e4',
  primary300: '#5eead4',
  primary400: '#2dd4bf',
  primary500: '#14b8a6',
  primary600: '#0f766e',
  primary700: '#115e59',
  primary800: '#134e4a',

  accent50: '#fffbeb',
  accent200: '#fde68a',
  accent500: '#f59e0b',
  accent600: '#d97706',

  success: '#16a34a',
  success50: '#f0fdf4',
  success200: '#bbf7d0',
  success500: '#16a34a',
  success700: '#15803d',

  warning: '#d97706',
  warning50: '#fffbeb',
  warning200: '#fde68a',
  warning500: '#d97706',
  warning700: '#b45309',

  danger: '#dc2626',
  danger50: '#fef2f2',
  danger200: '#fecaca',
  danger400: '#f87171',
  danger500: '#dc2626',
  danger600: '#b91c1c',
  danger700: '#991b1b',

  cyan600: '#0e7490',
  indigo600: '#4338ca',
  violet600: '#6d28d9',

  primaryAlpha15: 'rgba(15, 118, 110, 0.14)',
  slateAlpha12: 'rgba(20, 32, 38, 0.11)',
})

export const EVENT_COLORS = Object.freeze({
  default: BASE_COLORS.primary600,
  byType: Object.freeze({
    meeting: BASE_COLORS.primary600,
    presentation: BASE_COLORS.accent600,
    exam: BASE_COLORS.danger500,
    report: BASE_COLORS.violet600,
    activity: BASE_COLORS.success500,
    workshop: BASE_COLORS.cyan600,
    class: BASE_COLORS.indigo600,
    deadline: BASE_COLORS.danger600,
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
    BASE_COLORS.indigo600,
    BASE_COLORS.success500,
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
  general: BASE_COLORS.accent600,
  fallback: BASE_COLORS.slate400,
})

export const CHART_COLORS = Object.freeze({
  eventsOccurred: BASE_COLORS.primary600,
  eventsUpcoming: BASE_COLORS.primary300,
  responseSeries: Object.freeze([
    BASE_COLORS.primary600,
    BASE_COLORS.accent500,
    BASE_COLORS.success500,
  ]),
  responseSeriesHover: Object.freeze([
    BASE_COLORS.primary700,
    BASE_COLORS.accent600,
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
  info: BASE_COLORS.cyan600,
  background: BASE_COLORS.slate50,
  surface: BASE_COLORS.white,
})

export const VUETIFY_DARK_THEME_COLORS = Object.freeze({
  primary: '#14b8a6',
  secondary: '#f59e0b',
  success: '#22c55e',
  warning: '#f59e0b',
  error: '#ef4444',
  info: '#38bdf8',
  background: '#0b1117',
  surface: '#111922',
})
