import { createPinia } from 'pinia'
import { setupNotificationHandlers } from '@/modules/Notification'
import router from '@/router'
import { i18n } from './i18n'
import { installStaleChunkReload } from './staleChunkReload'
import { vuetify } from './vuetify'

const MODULE_BOOTSTRAPPERS = [setupNotificationHandlers]

export function registerPlugins(app) {
  app.use(createPinia())
  app.use(i18n)
  app.use(router)
  app.use(vuetify)

  installStaleChunkReload(router)
  MODULE_BOOTSTRAPPERS.forEach((bootstrap) => bootstrap(app))
}
