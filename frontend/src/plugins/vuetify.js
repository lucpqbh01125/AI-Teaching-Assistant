import 'vuetify/styles'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'
import { mdi } from 'vuetify/iconsets/mdi'
import { VUETIFY_THEME_COLORS } from '@/assets/base/colors'

export const vuetify = createVuetify({
  components,
  directives,
  theme: {
    defaultTheme: 'light',
    themes: {
      light: {
        dark: false,
        colors: VUETIFY_THEME_COLORS,
      },
    },
  },
  icons: {
    defaultSet: 'mdi',
    sets: { mdi },
  },
})

export default vuetify
