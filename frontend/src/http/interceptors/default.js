import { isCanceledError } from '@/utils/error'

/**
 * Attach DIP-compliant request & response interceptors to an Axios client.
 * All external concerns (token persistence, unauthorized handling, error reporting)
 * are injected as abstractions rather than hardcoded browser globals.
 */
export function applyDefaultInterceptors(
  client,
  {
    tokenStorage = null,
    authExemptPaths = [],
    onUnauthorized = null,
    onError = null,
  } = {}
) {
  const initialToken = tokenStorage?.get?.()
  if (initialToken) {
    client.defaults.headers.common.Authorization = `Bearer ${initialToken}`
  }

  client.interceptors.request.use(
    (config) => {
      const token = tokenStorage?.get?.()
      if (token) {
        config.headers = config.headers || {}
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    },
    (error) => Promise.reject(error)
  )

  client.interceptors.response.use(
    (response) => {
      if (response.config?.rawResponse) {
        return response
      }

      const payload = response.data
      if (
        payload &&
        typeof payload === 'object' &&
        !Array.isArray(payload) &&
        !(payload instanceof Blob) &&
        response.headers?.date
      ) {
        payload._serverTime = response.headers.date
      }
      return payload
    },
    (error) => {
      if (isCanceledError(error)) {
        return Promise.reject(error)
      }

      const status = error?.response?.status
      const requestUrl = error?.config?.url || ''
      const isAuthEndpoint = authExemptPaths.some((path) => requestUrl.includes(path))

      if (status === 401 && !isAuthEndpoint) {
        tokenStorage?.clear?.()
        delete client.defaults.headers.common.Authorization
        onUnauthorized?.(error)
        return Promise.reject(error)
      }

      if (!error?.config?.silentError) {
        onError?.(error)
      }

      return Promise.reject(error)
    }
  )

  return client
}
