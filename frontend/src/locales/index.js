import { STORAGE_KEYS } from '@/constants'
import { StorageService } from '@/services/storage.service'
import en from './en'
import vi from './vi'

export const SUPPORTED_LOCALES = Object.freeze([
  { code: 'vi', label: 'Tiếng Việt', shortLabel: 'VI', intlLocale: 'vi-VN' },
  { code: 'en', label: 'English', shortLabel: 'EN', intlLocale: 'en-US' },
])

export const DEFAULT_LOCALE = 'vi'

const VALID_CODES = new Set(SUPPORTED_LOCALES.map((item) => item.code))

export function normalizeLocale(code) {
  const normalized = String(code || '')
    .toLowerCase()
    .trim()
  if (VALID_CODES.has(normalized)) return normalized
  if (normalized.startsWith('en')) return 'en'
  if (normalized.startsWith('vi')) return 'vi'
  return DEFAULT_LOCALE
}

export function getInitialLocale() {
  const saved = StorageService.get(STORAGE_KEYS.USER_LANGUAGE)
  if (saved) return normalizeLocale(saved)
  return DEFAULT_LOCALE
}

export function persistLocale(code) {
  const normalized = normalizeLocale(code)
  StorageService.set(STORAGE_KEYS.USER_LANGUAGE, normalized)
  return normalized
}

export function resolveIntlLocale(code) {
  const matched = SUPPORTED_LOCALES.find((item) => item.code === normalizeLocale(code))
  return matched ? matched.intlLocale : 'vi-VN'
}

export const messages = {
  en,
  vi,
}
