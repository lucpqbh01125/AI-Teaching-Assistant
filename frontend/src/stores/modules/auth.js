import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { AccountApi, ProfileApi } from '@/api'
import { http } from '@/http'
import { TokenStorage } from '@/services/storage.service'
import { useChatbotStore } from '@/stores/modules/chatbot'
import { useFeedbackStore } from '@/stores/modules/feedback'
import { useLayoutStore } from '@/stores/modules/layout'
import { useNotificationStore } from '@/stores/modules/notification'
import { isTokenExpired } from '@/utils/jwt'
import { createInvalidResponseError } from '@/utils/list'
import { toFormUrlEncoded } from '@/utils/payload'

export const useAuthStore = defineStore('auth', () => {
  const jwt = ref(TokenStorage.get())
  const refreshToken = ref(TokenStorage.getRefresh())
  const user = ref(null)
  let sessionEpoch = 0
  let fetchUserAbortController = null

  const isAuthenticated = computed(() => Boolean(jwt.value) && !isTokenExpired(jwt.value))

  function setJwt(token, nextRefreshToken = undefined) {
    jwt.value = token
    if (token) {
      TokenStorage.set(token)
      http.defaults.headers.common.Authorization = `Bearer ${token}`
      if (nextRefreshToken !== undefined) {
        refreshToken.value = nextRefreshToken || null
        TokenStorage.setRefresh(nextRefreshToken || null)
      }
    } else {
      refreshToken.value = null
      TokenStorage.clear()
      delete http.defaults.headers.common.Authorization
    }
  }

  function setUser(nextUser) {
    user.value = nextUser
  }

  function clearSession() {
    sessionEpoch += 1
    fetchUserAbortController?.abort()
    fetchUserAbortController = null
    setJwt(null)
    user.value = null
    useNotificationStore().reset()
    useChatbotStore().reset()
    const feedbackStore = useFeedbackStore()
    if (feedbackStore.confirmDialog.visible) {
      feedbackStore.resolveConfirm(false)
    }
    const layoutStore = useLayoutStore()
    layoutStore.clearDynamicBreadcrumbs()
    layoutStore.closeMobileMenu()
  }

  async function fetchUser() {
    if (!isAuthenticated.value) {
      user.value = null
      return null
    }
    const activeEpoch = sessionEpoch
    fetchUserAbortController?.abort()
    fetchUserAbortController = new AbortController()
    const signal = fetchUserAbortController.signal
    try {
      const profile = await ProfileApi.getMe({ silentError: true, signal })
      if (activeEpoch !== sessionEpoch || signal.aborted) {
        return null
      }
      if (!profile || typeof profile !== 'object' || Array.isArray(profile)) {
        throw createInvalidResponseError('Invalid user profile response')
      }
      setUser(profile)
      return profile
    } catch (error) {
      if (activeEpoch !== sessionEpoch || signal.aborted) {
        return null
      }
      const status = error?.response?.status
      if (status === 401 || status === 403) {
        clearSession()
      }
      throw error
    }
  }

  async function login(credentials) {
    const payload = toFormUrlEncoded({
      username: credentials.username,
      password: credentials.password,
    })
    const data = await AccountApi.login(payload, { silentError: true })
    if (
      !data ||
      typeof data !== 'object' ||
      typeof data.access_token !== 'string' ||
      data.access_token.trim() === ''
    ) {
      throw createInvalidResponseError('Missing access_token in login response')
    }
    // Clear any previous user's cached domain stores before switching session
    useNotificationStore().reset()
    useChatbotStore().reset()
    setJwt(data.access_token, data.refresh_token || null)
    await fetchUser()
    return jwt.value
  }

  function logout() {
    const activeToken = jwt.value || TokenStorage.get()
    const activeRefreshToken = refreshToken.value || TokenStorage.getRefresh() || null
    if (activeToken && !isTokenExpired(activeToken)) {
      void AccountApi.logout(activeRefreshToken, {
        silentError: true,
        _explicitAuth: true,
        headers: { Authorization: `Bearer ${activeToken}` },
      }).catch(() => {})
    }
    clearSession()
  }

  async function updateUser(userData) {
    const updated = await ProfileApi.updateMe(userData, { silentError: true })
    if (!updated || typeof updated !== 'object' || Array.isArray(updated)) {
      throw createInvalidResponseError('Invalid user profile update response')
    }
    setUser(updated)
    return updated
  }

  return {
    jwt,
    refreshToken,
    user,
    isAuthenticated,
    setJwt,
    setUser,
    clearSession,
    login,
    logout,
    fetchUser,
    updateUser,
  }
})
