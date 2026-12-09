import { createPinia } from 'pinia'
import { setupNotificationHandlers } from '@/modules/Notification'
import router from '@/router'
import ToastService from '@/services/toast.service'
import { logger } from '@/utils/logger'
import { i18n, translate } from './i18n'
import { installStaleChunkReload } from './staleChunkReload'
import { vuetify } from './vuetify'

const MODULE_BOOTSTRAPPERS = [setupNotificationHandlers]

export function registerPlugins(app) {
  app.use(createPinia())
  app.use(i18n)
  app.use(router)
  app.use(vuetify)

  app.config.errorHandler = (error, _instance, info) => {
    logger.error('VueGlobalErrorHandler', `Unhandled runtime error (${info})`, error)
    ToastService.error(translate('errors.unexpected'))
  }

  installStaleChunkReload(router)
  MODULE_BOOTSTRAPPERS.forEach((bootstrap) => bootstrap(app))
}
