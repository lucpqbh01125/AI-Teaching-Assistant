import { translate } from '@/plugins/i18n'
import ToastService from '@/services/toast.service'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'

/**
 * Centralized HTTP error handler (Foxgo pattern).
 * Silently ignores aborted/canceled requests and avoids leaking sensitive payloads.
 */
export function handleCommonError(error) {
  if (isCanceledError(error)) {
    return
  }

  const status = error?.response?.status
  const message = extractApiErrorMessage(error, translate('errors.unexpected'))

  if (!error?.response) {
    if (error?.code === 'ECONNABORTED') {
      ToastService.error(translate('errors.timeout'))
      return
    }
    if (error?.isAxiosError) {
      ToastService.error(translate('errors.network'))
      return
    }
    ToastService.error(message || translate('errors.unexpected'))
    return
  }

  switch (status) {
    case 401:
      // Handled by auth interceptor redirect
      break
    case 403:
      ToastService.error(message || translate('errors.forbidden'))
      break
    case 404:
      ToastService.warn(message || translate('errors.notFound'))
      break
    case 422:
    case 400:
      ToastService.error(message)
      break
    default:
      if (status >= 500) {
        ToastService.error(translate('errors.server'))
      } else {
        ToastService.error(message)
      }
  }
}

export default handleCommonError
