/**
 * Consolidated local-timezone datetime conversion helpers for calendar forms and API payloads.
 */

const pad2 = (n) => String(n).padStart(2, '0')

export function parseToDate(input) {
  if (input === null || input === undefined || input === '') return null
  if (input instanceof Date) {
    return Number.isNaN(input.getTime()) ? null : input
  }
  if (typeof input === 'number') {
    if (!Number.isFinite(input)) return null
    const parsed = new Date(input)
    return Number.isNaN(parsed.getTime()) ? null : parsed
  }
  if (typeof input !== 'string') return null

  const trimmed = input.trim()
  if (!trimmed) return null

  // Match YYYY-MM-DD[T ]HH:mm(:ss(.ffffff)) without timezone designator as local time (Safari-safe)
  const localMatch = trimmed.match(
    /^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2})(?::(\d{2})(?:\.(\d{1,6}))?)?)?$/,
  )
  if (localMatch) {
    const [, y, m, d, hh = '00', mm = '00', ss = '00', frac = '0'] = localMatch
    const year = Number(y)
    const month = Number(m)
    const day = Number(d)
    const ms = Number(frac.slice(0, 3).padEnd(3, '0'))
    const parsed = new Date(year, month - 1, day, Number(hh), Number(mm), Number(ss), ms)
    if (
      Number.isNaN(parsed.getTime()) ||
      parsed.getFullYear() !== year ||
      parsed.getMonth() !== month - 1 ||
      parsed.getDate() !== day
    ) {
      return null
    }
    return parsed
  }

  // Normalize space separator before timezone offset for Safari compatibility
  const normalized = trimmed.replace(/^(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2})/, '$1T$2')
  const parsed = new Date(normalized)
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
 * Convert Date or datetime string into backend UTC ISO-8601 string (`YYYY-MM-DDTHH:mm:ss.sssZ`).
 * Always includes explicit UTC offset so backend `to_utc()` never shifts local times by ±timezone.
 */
export function toBackendDatetime(input) {
  const date = parseToDate(input)
  if (!date) return ''
  return date.toISOString()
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
 * Validate whether a string/Date represents a valid datetime.
 */
export function isValidDatetime(input) {
  return parseToDate(input) !== null
}
