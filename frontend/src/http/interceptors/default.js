import { isCanceledError } from '@/utils/error'

/**
 * Attach DIP-compliant request & response interceptors to an Axios client.
 * Supports single-flight 401 refresh-token queuing to prevent thundering-herd logouts.
 */
export function applyDefaultInterceptors(
  client,
  {
    tokenStorage = null,
    authExemptPaths = [],
    refreshAccessToken = null,
    onUnauthorized = null,
    onError = null,
  } = {},
) {
  const initialToken = tokenStorage?.get?.()
  if (initialToken) {
    client.defaults.headers.common.Authorization = `Bearer ${initialToken}`
  }

  let isRefreshing = false
  let failedQueue = []
  let unauthorizedNotified = false

  function processQueue(error, newToken = null) {
    const queued = failedQueue
    failedQueue = []
    for (const entry of queued) {
      if (error) {
        entry.reject(error)
      } else {
        entry.resolve(newToken)
      }
    }
  }

  function triggerUnauthorizedOnce(error) {
    tokenStorage?.clear?.()
    delete client.defaults.headers.common.Authorization
    if (!unauthorizedNotified) {
      unauthorizedNotified = true
      onUnauthorized?.(error)
      Promise.resolve().then(() => {
        unauthorizedNotified = false
      })
    }
  }

  client.interceptors.request.use(
    (config) => {
      config.headers = config.headers || {}
      if (!config._explicitAuth) {
        const token = tokenStorage?.get?.()
        if (token) {
          config.headers.Authorization = `Bearer ${token}`
        } else if (!config.headers.Authorization && !config.headers.authorization) {
          delete config.headers.Authorization
        }
      }
      return config
    },
    (error) => Promise.reject(error),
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
    async (error) => {
      if (isCanceledError(error)) {
        return Promise.reject(error)
      }

      const status = error?.response?.status
      const originalRequest = error?.config || {}
      const requestUrl = originalRequest.url || ''
      const isAuthEndpoint = authExemptPaths.some((path) => requestUrl.includes(path))

      if (status === 401 && !isAuthEndpoint) {
        const skipAuthRetry = Boolean(
          originalRequest.skipAuthRetry || originalRequest.meta?.skipAuthRetry,
        )
        const hasRefresh =
          typeof refreshAccessToken === 'function' && Boolean(tokenStorage?.getRefresh?.())

        if (hasRefresh && !originalRequest._retry && !skipAuthRetry) {
          if (isRefreshing) {
            return new Promise((resolve, reject) => {
              failedQueue.push({ resolve, reject })
            }).then((newToken) => {
              if (originalRequest.signal?.aborted) {
                const abortError = new Error('Request canceled')
                abortError.code = 'ERR_CANCELED'
                return Promise.reject(abortError)
              }
              originalRequest._retry = true
              originalRequest.headers = originalRequest.headers || {}
              originalRequest.headers.Authorization = `Bearer ${newToken}`
              return client(originalRequest)
            })
          }

          originalRequest._retry = true
          isRefreshing = true

          try {
            const newToken = await refreshAccessToken(client)
            if (!newToken) {
              throw error
            }
            client.defaults.headers.common.Authorization = `Bearer ${newToken}`
            processQueue(null, newToken)
            if (originalRequest.signal?.aborted) {
              const abortError = new Error('Request canceled')
              abortError.code = 'ERR_CANCELED'
              return Promise.reject(abortError)
            }
            originalRequest.headers = originalRequest.headers || {}
            originalRequest.headers.Authorization = `Bearer ${newToken}`
            return client(originalRequest)
          } catch (refreshError) {
            processQueue(refreshError, null)
            triggerUnauthorizedOnce(refreshError)
            return Promise.reject(refreshError)
          } finally {
            isRefreshing = false
          }
        }

        if (!skipAuthRetry) {
          triggerUnauthorizedOnce(error)
        }
        return Promise.reject(error)
      }

      if (!originalRequest.silentError) {
        onError?.(error)
      }

      return Promise.reject(error)
    },
  )

  return client
}
