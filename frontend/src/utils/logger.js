/**
 * Dev-gated logger with PII scrubbing (never logs sensitive keys or in production).
 */

const SENSITIVE_KEY_FRAGMENTS = [
  'password',
  'token',
  'authorization',
  'secret',
  'email',
  'phone',
  'cookie',
  'tax_code',
  'taxcode',
  'address',
  'billing',
]

function sanitizeMeta(value, seen = new WeakSet()) {
  if (value === null || value === undefined || typeof value !== 'object') {
    return value
  }
  if (seen.has(value)) {
    return '[Circular]'
  }
  seen.add(value)

  if (Array.isArray(value)) {
    return value.map((item) => sanitizeMeta(item, seen))
  }

  const sanitized = {}
  for (const [key, val] of Object.entries(value)) {
    const lower = key.toLowerCase()
    if (SENSITIVE_KEY_FRAGMENTS.some((frag) => lower.includes(frag))) {
      sanitized[key] = '[REDACTED]'
    } else {
      sanitized[key] = sanitizeMeta(val, seen)
    }
  }
  return sanitized
}

const isDev = Boolean(import.meta.env?.DEV)

export const logger = Object.freeze({
  debug(tag, message, meta) {
    if (!isDev) return
    if (meta !== undefined) {
      console.debug(`[${tag}] ${message}`, sanitizeMeta(meta))
    } else {
      console.debug(`[${tag}] ${message}`)
    }
  },
  warn(tag, message, meta) {
    if (!isDev) return
    if (meta !== undefined) {
      console.warn(`[${tag}] ${message}`, sanitizeMeta(meta))
    } else {
      console.warn(`[${tag}] ${message}`)
    }
  },
  error(tag, message, error) {
    if (!isDev) return
    const safeDetail =
      error instanceof Error
        ? { name: error.name, status: error.response?.status }
        : sanitizeMeta(error)
    console.error(`[${tag}] ${message}`, safeDetail)
  },
})
