import { PAGINATION } from '@/constants'

/**
 * Build a clean query parameter object for list endpoints.
 * Strips null, undefined, and blank string values while applying pagination defaults.
 */
export function buildListParams(params = {}, defaults = {}) {
  const merged = {
    skip: PAGINATION.DEFAULT_SKIP,
    limit: PAGINATION.MAX_LIMIT,
    ...defaults,
    ...params,
  }

  const normalized = Object.entries(merged).reduce((accumulator, [key, value]) => {
    if (value === null || value === undefined) return accumulator
    if (typeof value === 'string') {
      const trimmed = value.trim()
      if (!trimmed) return accumulator
      accumulator[key] = trimmed
      return accumulator
    }
    accumulator[key] = value
    return accumulator
  }, {})

  if (normalized.skip !== undefined) {
    const parsedSkip = Number.parseInt(normalized.skip, 10)
    normalized.skip = Number.isFinite(parsedSkip)
      ? Math.max(0, parsedSkip)
      : PAGINATION.DEFAULT_SKIP
  }
  if (normalized.limit !== undefined) {
    const parsedLimit = Number.parseInt(normalized.limit, 10)
    normalized.limit = Number.isFinite(parsedLimit)
      ? Math.min(PAGINATION.MAX_LIMIT, Math.max(1, parsedLimit))
      : PAGINATION.DEFAULT_LIMIT
  }

  return normalized
}

export function createInvalidResponseError(message = 'Invalid API response structure') {
  const error = new Error(message)
  error.code = 'ERR_INVALID_RESPONSE'
  return error
}

/**
 * Strictly parse a non-negative finite number, rejecting null, '', whitespace, booleans, objects, and arrays.
 */
export function parseStrictNonNegativeNumber(raw) {
  if (raw === null || raw === undefined || typeof raw === 'boolean' || typeof raw === 'object') {
    return null
  }
  if (typeof raw === 'string' && raw.trim() === '') {
    return null
  }
  const parsedNumber = Number(raw)
  if (!Number.isFinite(parsedNumber) || parsedNumber < 0) {
    return null
  }
  return parsedNumber
}

/**
 * Strictly parse a non-negative safe integer for counts (total, unread_count, pagination).
 */
export function parseStrictNonNegativeInteger(raw) {
  const parsedNumber = parseStrictNonNegativeNumber(raw)
  if (parsedNumber === null || !Number.isInteger(parsedNumber)) {
    return null
  }
  return parsedNumber
}

/**
 * Normalize backend list payloads into a consistent { items, total } contract.
 * Throws ERR_INVALID_RESPONSE on malformed payloads instead of silently coercing to [].
 */
export function normalizeListResponse(payload, itemsKey = 'items') {
  if (Array.isArray(payload)) {
    return {
      items: payload,
      total: payload.length,
    }
  }

  if (!payload || typeof payload !== 'object') {
    throw createInvalidResponseError('Expected list response object or array')
  }

  const rawItems = payload[itemsKey]
  if (!Array.isArray(rawItems)) {
    throw createInvalidResponseError(`Expected array at response.${itemsKey}`)
  }

  const rawTotal = payload.total
  if (rawTotal !== undefined) {
    const parsedTotal = parseStrictNonNegativeInteger(rawTotal)
    if (parsedTotal === null) {
      throw createInvalidResponseError('Expected non-negative integer response.total')
    }
    return {
      items: rawItems,
      total: parsedTotal,
    }
  }

  return {
    items: rawItems,
    total: rawItems.length,
  }
}
