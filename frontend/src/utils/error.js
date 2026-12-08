import { translate } from '@/plugins/i18n'

/**
 * Centralized API error normalization (never leaks raw Axios/HTTP technical strings to users).
 */

export function isCanceledError(error) {
  return (
    error?.code === 'ERR_CANCELED' ||
    error?.name === 'CanceledError' ||
    error?.name === 'AbortError'
  )
}

export function extractApiErrorMessage(error, fallback) {
  const defaultFallback = fallback || translate('errors.unexpected')
  if (!error) return defaultFallback

  const detail = error.response?.data?.detail
  if (typeof detail === 'string' && detail.trim()) {
    return detail.trim()
  }
  if (Array.isArray(detail) && detail.length > 0) {
    const first = detail[0]
    if (typeof first === 'string') return first
    if (typeof first?.msg === 'string') return first.msg
  }

  const apiMessage = error.response?.data?.message
  if (typeof apiMessage === 'string' && apiMessage.trim()) {
    return apiMessage.trim()
  }

  return defaultFallback
}
