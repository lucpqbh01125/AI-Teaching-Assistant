import { createI18n } from 'vue-i18n'
import {
  DEFAULT_LOCALE,
  getInitialLocale,
  messages,
  normalizeLocale,
  persistLocale,
  resolveIntlLocale,
} from '@/locales'

const initialLocale = getInitialLocale()

export const i18n = createI18n({
  legacy: false,
  globalInjection: true,
  locale: initialLocale,
  fallbackLocale: DEFAULT_LOCALE,
  messages,
})

if (typeof document !== 'undefined') {
  document.documentElement.lang = initialLocale
}

export function setAppLocale(nextLocale) {
  const normalized = persistLocale(nextLocale)
  i18n.global.locale.value = normalized
  if (typeof document !== 'undefined') {
    document.documentElement.lang = normalized
  }
  return normalized
}

export function getAppLocale() {
  return normalizeLocale(i18n.global.locale.value)
}

export function getAppIntlLocale() {
  return resolveIntlLocale(i18n.global.locale.value)
}

export function translate(key, params) {
  return params ? i18n.global.t(key, params) : i18n.global.t(key)
}

export default i18n
