import { defineStore } from 'pinia'
import { http } from '@/http'
import { AccountApi, ProfileApi } from '@/api'
import { TokenStorage } from '@/services/storage.service'
import { useNotificationStore } from '@/stores/modules/notification'
import { useChatbotStore } from '@/stores/modules/chatbot'
import { isTokenExpired } from '@/utils/jwt'
import { toFormUrlEncoded } from '@/utils/payload'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    jwt: TokenStorage.get(),
    user: null,
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.jwt) && !isTokenExpired(state.jwt),
  },
  actions: {
    setJwt(token) {
      this.jwt = token
      if (token) {
        TokenStorage.set(token)
        http.defaults.headers.common.Authorization = `Bearer ${token}`
      } else {
        TokenStorage.clear()
        delete http.defaults.headers.common.Authorization
      }
    },
    async login(credentials) {
      const payload = toFormUrlEncoded({
        username: credentials.username,
        password: credentials.password,
      })
      const data = await AccountApi.login(payload, { silentError: true })
      this.setJwt(data.access_token)
      await this.fetchUser()
      return this.jwt
    },
    clearSession() {
      this.setJwt(null)
      this.user = null
      useNotificationStore().reset()
      useChatbotStore().reset()
    },
    logout() {
      this.clearSession()
    },
    setUser(user) {
      this.user = user
    },
    async updateUser(userData) {
      const updated = await ProfileApi.updateMe(userData, { silentError: true })
      this.setUser(updated)
      return updated
    },
    async fetchUser() {
      if (!this.isAuthenticated) {
        this.user = null
        return null
      }
      try {
        const user = await ProfileApi.getMe({ silentError: true })
        this.setUser(user)
        return user
      } catch (error) {
        this.clearSession()
        throw error
      }
    },
  },
})
