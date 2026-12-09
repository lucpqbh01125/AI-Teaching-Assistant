import { APP_ICONS } from '@/constants'
import { useFeedbackStore } from '@/stores/modules/feedback'

/**
 * Dedicated confirmation dialog service (ISP — decoupled from ToastService).
 */
const ConfirmService = {
  open(options = {}) {
    return useFeedbackStore().openConfirm(options)
  },

  danger(options = {}) {
    return useFeedbackStore().openConfirm({
      color: 'danger',
      icon: APP_ICONS.DELETE,
      ...options,
    })
  },

  warning(options = {}) {
    return useFeedbackStore().openConfirm({
      color: 'warning',
      icon: APP_ICONS.ERROR_OUTLINE,
      ...options,
    })
  },
}

export default ConfirmService
