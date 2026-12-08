/**
 * Consolidated local-timezone datetime conversion helpers for calendar forms and API payloads.
 */

const pad2 = (n) => String(n).padStart(2, '0')

function parseToDate(input) {
  if (!input) return null
  if (input instanceof Date) {
    return Number.isNaN(input.getTime()) ? null : input
  }
  if (typeof input !== 'string') return null

  const trimmed = input.trim()
  if (!trimmed) return null

  // Match YYYY-MM-DD[T ]HH:mm(:ss) without timezone designator as local time
  const localMatch = trimmed.match(
    /^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2})(?::(\d{2}))?)?$/
  )
  if (localMatch) {
    const [, y, m, d, hh = '00', mm = '00', ss = '00'] = localMatch
    const parsed = new Date(
      Number(y),
      Number(m) - 1,
      Number(d),
      Number(hh),
      Number(mm),
      Number(ss)
    )
    return Number.isNaN(parsed.getTime()) ? null : parsed
  }

  const parsed = new Date(trimmed)
  return Number.isNaN(parsed.getTime()) ? null : parsed
}

/**
 * Convert Date or datetime string into `<input type="datetime-local">` value (`YYYY-MM-DDTHH:mm`).
 */
export function toDatetimeLocal(input) {
  const date = parseToDate(input)
  if (!date) return ''
  return `${date.getFullYear()}-${pad2(date.getMonth() + 1)}-${pad2(date.getDate())}T${pad2(date.getHours())}:${pad2(date.getMinutes())}`
}

/**
 * Convert Date or datetime string into backend ISO local string (`YYYY-MM-DDTHH:mm:ss`).
 */
export function toBackendDatetime(input) {
  const date = parseToDate(input)
  if (!date) return ''
  return `${date.getFullYear()}-${pad2(date.getMonth() + 1)}-${pad2(date.getDate())}T${pad2(date.getHours())}:${pad2(date.getMinutes())}:${pad2(date.getSeconds())}`
}

/**
 * Convert Date or datetime string into Schedule-X display format (`YYYY-MM-DD HH:mm`).
 */
export function toDisplayDatetime(input) {
  const date = parseToDate(input)
  if (!date) return ''
  return `${date.getFullYear()}-${pad2(date.getMonth() + 1)}-${pad2(date.getDate())} ${pad2(date.getHours())}:${pad2(date.getMinutes())}`
}

/**
 * Return current local time formatted for `datetime-local`.
 */
export function getCurrentDatetimeLocal() {
  return toDatetimeLocal(new Date())
}

/**
 * Add `hours` to a datetime string or Date and return formatted `YYYY-MM-DDTHH:mm`.
 */
export function addHours(input, hours = 1) {
  const base = parseToDate(input) || new Date()
  const next = new Date(base.getTime() + hours * 60 * 60 * 1000)
  return toDatetimeLocal(next)
}

/**
 * Format duration between two timestamps into human-readable text.
 */
export function formatEventDuration(startTime, endTime) {
  const start = parseToDate(startTime)
  const end = parseToDate(endTime)
  if (!start || !end) return ''

  const diffMinutes = Math.max(0, Math.floor((end.getTime() - start.getTime()) / 60000))
  const hours = Math.floor(diffMinutes / 60)
  const minutes = diffMinutes % 60
  if (hours === 0) return `${minutes} min`
  if (minutes === 0) return `${hours} hr`
  return `${hours} hr ${minutes} min`
}

/**
 * Validate whether a string/Date represents a valid datetime.
 */
export function isValidDatetime(input) {
  return parseToDate(input) !== null
}
