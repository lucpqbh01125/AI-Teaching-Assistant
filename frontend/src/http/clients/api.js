import { API_ENDPOINTS, APP_DOM_EVENTS, HTTP_TIMEOUT_MS } from '@/constants'
import { createClient } from '@/http/createClient'
import { applyDefaultInterceptors } from '@/http/interceptors/default'
import { TokenStorage } from '@/services/storage.service'
import { handleCommonError } from '@/utils/handleCommonError'

function handleSessionUnauthorized() {
  TokenStorage.clear()
  window.dispatchEvent(new CustomEvent(APP_DOM_EVENTS.AUTH_UNAUTHORIZED))
}

async function refreshSessionToken(client) {
  const refreshToken = TokenStorage.getRefresh()
  if (!refreshToken) return null

  const data = await client.post(
    API_ENDPOINTS.AUTH.REFRESH,
    { refresh_token: refreshToken },
    { silentError: true },
  )
  if (!data || typeof data !== 'object' || typeof data.access_token !== 'string') {
    return null
  }
  TokenStorage.set(data.access_token)
  const nextRefreshToken =
    typeof data.refresh_token === 'string' && data.refresh_token.trim() !== ''
      ? data.refresh_token
      : refreshToken
  if (data.refresh_token) {
    TokenStorage.setRefresh(data.refresh_token)
  }
  window.dispatchEvent(
    new CustomEvent(APP_DOM_EVENTS.AUTH_TOKEN_REFRESHED, {
      detail: {
        accessToken: data.access_token,
        refreshToken: nextRefreshToken,
      },
    }),
  )
  return data.access_token
}

const apiClient = applyDefaultInterceptors(
  createClient({
    baseURL: import.meta.env.VITE_API_URL,
    timeout: HTTP_TIMEOUT_MS,
  }),
  {
    tokenStorage: TokenStorage,
    authExemptPaths: [
      API_ENDPOINTS.AUTH.LOGIN,
      API_ENDPOINTS.AUTH.REGISTER,
      API_ENDPOINTS.AUTH.REFRESH,
      API_ENDPOINTS.AUTH.LOGOUT,
    ],
    refreshAccessToken: refreshSessionToken,
    onUnauthorized: handleSessionUnauthorized,
    onError: handleCommonError,
  },
)

export default apiClient
