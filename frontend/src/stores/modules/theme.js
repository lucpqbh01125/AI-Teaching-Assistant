import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { vuetify } from '@/plugins/vuetify'

const THEME_STORAGE_KEY = 'app_theme'

function applyDocumentTheme(themeName) {
  const normalized = themeName === 'dark' ? 'dark' : 'light'
  if (typeof document !== 'undefined') {
    document.documentElement.setAttribute('data-theme', normalized)
    document.documentElement.classList.toggle('dark', normalized === 'dark')
  }
  if (vuetify?.theme?.global?.name) {
    vuetify.theme.global.name.value = normalized
  }
  if (typeof window !== 'undefined') {
    window.localStorage.setItem(THEME_STORAGE_KEY, normalized)
  }
}

export const useThemeStore = defineStore('theme', () => {
  const initial =
    typeof window !== 'undefined' && window.localStorage.getItem(THEME_STORAGE_KEY) === 'dark'
      ? 'dark'
      : 'light'

  const theme = ref(initial)
  const isDark = computed(() => theme.value === 'dark')

  applyDocumentTheme(theme.value)

  function setTheme(nextTheme) {
    const normalized = nextTheme === 'dark' ? 'dark' : 'light'
    theme.value = normalized
    applyDocumentTheme(normalized)
  }

  function toggleTheme() {
    setTheme(isDark.value ? 'light' : 'dark')
  }

  return {
    theme,
    isDark,
    setTheme,
    toggleTheme,
  }
})
