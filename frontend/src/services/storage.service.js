import { STORAGE_KEYS } from '@/constants'

/**
 * Storage abstraction (DIP) — isolates persistence from browser globals
 * and guards against restricted/private-browsing storage errors.
 */
export const StorageService = Object.freeze({
  get(key, fallback = null) {
    try {
      const value = localStorage.getItem(key)
      return value === null ? fallback : value
    } catch {
      return fallback
    }
  },

  set(key, value) {
    try {
      localStorage.setItem(key, String(value))
    } catch {
      // Ignore storage write errors in restricted environments
    }
  },

  remove(key) {
    try {
      localStorage.removeItem(key)
    } catch {
      // Ignore storage remove errors in restricted environments
    }
  },
})

export const TokenStorage = Object.freeze({
  get: () => StorageService.get(STORAGE_KEYS.JWT_TOKEN, null),
  set: (token) => StorageService.set(STORAGE_KEYS.JWT_TOKEN, token),
  clear: () => StorageService.remove(STORAGE_KEYS.JWT_TOKEN),
})

export const PreferenceStorage = Object.freeze({
  getSidebarCollapsed: () => StorageService.get(STORAGE_KEYS.SIDEBAR_COLLAPSED, 'false') === 'true',
  setSidebarCollapsed: (collapsed) =>
    StorageService.set(STORAGE_KEYS.SIDEBAR_COLLAPSED, Boolean(collapsed)),
})

export const ProfileMetaStorage = Object.freeze({
  get(userKey) {
    if (!userKey) return {}
    const raw = StorageService.get(`ai_ta_profile_meta_${userKey}`, '')
    if (!raw) return {}
    try {
      const parsed = JSON.parse(raw)
      return parsed && typeof parsed === 'object' ? parsed : {}
    } catch {
      return {}
    }
  },

  set(userKey, data) {
    if (!userKey) return
    try {
      StorageService.set(`ai_ta_profile_meta_${userKey}`, JSON.stringify(data || {}))
    } catch {
      // Ignore serialization errors
    }
  },
})
