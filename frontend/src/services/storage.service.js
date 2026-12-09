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

  getJson(key, fallback = null) {
    const raw = this.get(key, null)
    if (raw === null) return fallback
    try {
      return JSON.parse(raw)
    } catch {
      return fallback
    }
  },

  setJson(key, value) {
    try {
      this.set(key, JSON.stringify(value))
    } catch {
      // Ignore serialization / quota errors
    }
  },
})

export const TokenStorage = Object.freeze({
  get: () => StorageService.get(STORAGE_KEYS.JWT_TOKEN, null),
  set: (token) => StorageService.set(STORAGE_KEYS.JWT_TOKEN, token),
  getRefresh: () => StorageService.get(STORAGE_KEYS.REFRESH_TOKEN, null),
  setRefresh: (token) => {
    if (token) {
      StorageService.set(STORAGE_KEYS.REFRESH_TOKEN, token)
    } else {
      StorageService.remove(STORAGE_KEYS.REFRESH_TOKEN)
    }
  },
  clear: () => {
    StorageService.remove(STORAGE_KEYS.JWT_TOKEN)
    StorageService.remove(STORAGE_KEYS.REFRESH_TOKEN)
  },
})

export const PreferenceStorage = Object.freeze({
  getSidebarCollapsed: () => StorageService.get(STORAGE_KEYS.SIDEBAR_COLLAPSED, 'false') === 'true',
  setSidebarCollapsed: (collapsed) =>
    StorageService.set(STORAGE_KEYS.SIDEBAR_COLLAPSED, Boolean(collapsed)),
})
