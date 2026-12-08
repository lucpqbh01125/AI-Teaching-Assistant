import { UI_TIMING } from '@/constants'
import { useFeedbackStore } from '@/stores/modules/feedback'

/**
 * Dedicated toast notification facade (SRP & ISP).
 */
const ToastService = {
  success(message, timeout = UI_TIMING.TOAST_SUCCESS_MS) {
    useFeedbackStore().notify(message, 'success', timeout)
  },

  error(message, timeout = UI_TIMING.TOAST_ERROR_MS) {
    useFeedbackStore().notify(message, 'error', timeout)
  },

  warn(message, timeout = UI_TIMING.TOAST_WARNING_MS) {
    useFeedbackStore().notify(message, 'warning', timeout)
  },

  info(message, timeout = UI_TIMING.TOAST_DEFAULT_MS) {
    useFeedbackStore().notify(message, 'info', timeout)
  },
}

export default ToastService
