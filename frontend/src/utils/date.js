import { getAppIntlLocale, translate } from '@/plugins/i18n'
import { parseToDate } from '@/utils/timezone'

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
  const date = parseToDate(input)
  if (!date) return ''
  return `${date.getFullYear()}-${pad2(date.getMonth() + 1)}-${pad2(date.getDate())}`
}

/**
 * Format a timestamp into a short readable date string (falls back to '—' on invalid/empty).
 */
export function formatDate(input, locale) {
  const date = parseToDate(input)
  if (!date) return '—'
  return date.toLocaleDateString(locale || getAppIntlLocale(), {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}

/**
 * Format relative elapsed time while guarding against future/clock-skew timestamps.
 * Supports optional `referenceTime` (ms timestamp or Date) for reactive clocks and deterministic tests.
 */
export function formatTimeAgo(input, referenceTime = Date.now()) {
  const date = parseToDate(input)
  if (!date) return '—'

  let refMs = Date.now()
  if (referenceTime instanceof Date) {
    refMs = Number.isNaN(referenceTime.getTime()) ? Date.now() : referenceTime.getTime()
  } else if (
    referenceTime !== null &&
    referenceTime !== undefined &&
    typeof referenceTime !== 'boolean' &&
    typeof referenceTime !== 'object' &&
    !(typeof referenceTime === 'string' && referenceTime.trim() === '') &&
    Number.isFinite(Number(referenceTime))
  ) {
    refMs = Number(referenceTime)
  }

  const diffSeconds = Math.floor((refMs - date.getTime()) / 1000)
  if (diffSeconds < 60) return translate('time.justNow')

  const diffMinutes = Math.floor(diffSeconds / 60)
  if (diffMinutes < 60) return translate('time.minutesAgo', { count: diffMinutes })

  const diffHours = Math.floor(diffMinutes / 60)
  if (diffHours < 24) return translate('time.hoursAgo', { count: diffHours })

  const diffDays = Math.floor(diffHours / 24)
  if (diffDays < 30) return translate('time.daysAgo', { count: diffDays })

  return formatDate(date)
}
