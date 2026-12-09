import 'vuetify/styles'
import { createVuetify } from 'vuetify'
import { mdi } from 'vuetify/iconsets/mdi'
import { VUETIFY_DARK_THEME_COLORS, VUETIFY_THEME_COLORS } from '@/assets/base/colors'

const savedTheme =
  typeof window !== 'undefined' && window.localStorage.getItem('app_theme') === 'dark'
    ? 'dark'
    : 'light'

export const vuetify = createVuetify({
  theme: {
    defaultTheme: savedTheme,
    themes: {
      light: {
        dark: false,
        colors: VUETIFY_THEME_COLORS,
      },
      dark: {
        dark: true,
        colors: VUETIFY_DARK_THEME_COLORS,
      },
    },
  },
  icons: {
    defaultSet: 'mdi',
    sets: { mdi },
  },
})

export default vuetify
