import { getAppIntlLocale, translate } from '@/plugins/i18n'

/**
 * Shared local-date and relative-time formatting helpers.
 */

function pad2(value) {
  return String(value).padStart(2, '0')
}

/**
 * Format a Date (or date string) as local `YYYY-MM-DD` without UTC day-shift bugs.
 */
export function toLocalDateString(input) {
  if (!input) return ''
  const date = input instanceof Date ? input : new Date(input)
  if (Number.isNaN(date.getTime())) return ''
  return `${date.getFullYear()}-${pad2(date.getMonth() + 1)}-${pad2(date.getDate())}`
}

/**
 * Format a timestamp into a short readable date string (falls back to '—' on invalid/empty).
 */
export function formatDate(input, locale) {
  if (!input) return '—'
  const date = input instanceof Date ? input : new Date(input)
  if (Number.isNaN(date.getTime())) return '—'
  return date.toLocaleDateString(locale || getAppIntlLocale(), {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}

/**
 * Format relative elapsed time while guarding against future/clock-skew timestamps.
 */
export function formatTimeAgo(input) {
  if (!input) return translate('time.justNow')
  const date = input instanceof Date ? input : new Date(input)
  if (Number.isNaN(date.getTime())) return translate('time.justNow')

  const diffSeconds = Math.floor((Date.now() - date.getTime()) / 1000)
  if (diffSeconds < 60) return translate('time.justNow')

  const diffMinutes = Math.floor(diffSeconds / 60)
  if (diffMinutes < 60) return translate('time.minutesAgo', { count: diffMinutes })

  const diffHours = Math.floor(diffMinutes / 60)
  if (diffHours < 24) return translate('time.hoursAgo', { count: diffHours })

  const diffDays = Math.floor(diffHours / 24)
  if (diffDays < 30) return translate('time.daysAgo', { count: diffDays })

  return formatDate(date)
}
