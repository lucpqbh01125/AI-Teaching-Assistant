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

  return Object.entries(merged).reduce((acc, [key, value]) => {
    if (value === null || value === undefined) return acc
    if (typeof value === 'string') {
      const trimmed = value.trim()
      if (!trimmed) return acc
      acc[key] = trimmed
      return acc
    }
    acc[key] = value
    return acc
  }, {})
}

/**
 * Normalize backend list payloads into a consistent { items, total } contract.
 */
export function normalizeListResponse(payload, itemsKey = 'items') {
  if (Array.isArray(payload)) {
    return {
      items: payload,
      total: payload.length,
    }
  }

  const rawItems = payload?.[itemsKey]
  const items = Array.isArray(rawItems) ? rawItems : []
  const total = Number(payload?.total ?? items.length)

  return {
    items,
    total: Number.isNaN(total) ? items.length : total,
  }
}
