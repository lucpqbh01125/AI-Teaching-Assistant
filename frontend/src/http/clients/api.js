import { API_ENDPOINTS, APP_DOM_EVENTS, HTTP_TIMEOUT_MS } from '@/constants'
import { createClient } from '@/http/createClient'
import { applyDefaultInterceptors } from '@/http/interceptors/default'
import { TokenStorage } from '@/services/storage.service'
import { handleCommonError } from '@/utils/handleCommonError'

function handleSessionUnauthorized() {
  TokenStorage.remove()
  window.dispatchEvent(new CustomEvent(APP_DOM_EVENTS.AUTH_UNAUTHORIZED))
}

const apiClient = applyDefaultInterceptors(
  createClient({
    baseURL: import.meta.env.VITE_API_URL,
    timeout: HTTP_TIMEOUT_MS,
  }),
  {
    tokenStorage: TokenStorage,
    authExemptPaths: [API_ENDPOINTS.AUTH.LOGIN, API_ENDPOINTS.AUTH.REGISTER],
    onUnauthorized: handleSessionUnauthorized,
    onError: handleCommonError,
  }
)

export default apiClient
