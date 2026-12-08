import { defineStore } from 'pinia'
import { UI_TIMING } from '@/constants'
import { translate } from '@/plugins/i18n'

/**
 * Dedicated UI feedback store (ISP — toast snackbar & confirm dialog state).
 */
export const useFeedbackStore = defineStore('feedback', {
  state: () => ({
    snackbar: {
      visible: false,
      message: '',
      color: 'info',
      timeout: UI_TIMING.TOAST_DEFAULT_MS,
    },
    confirmDialog: {
      visible: false,
      title: '',
      message: '',
      confirmText: '',
      cancelText: '',
      color: 'primary',
      icon: '',
      _resolver: null,
    },
  }),
  actions: {
    notify(message, color = 'info', timeout = UI_TIMING.TOAST_DEFAULT_MS) {
      this.snackbar.message = String(message || '')
      this.snackbar.color = color
      this.snackbar.timeout = timeout
      this.snackbar.visible = true
    },
    openConfirm({
      title = translate('common.confirmAction'),
      message = translate('common.confirmProceed'),
      confirmText = translate('common.confirm'),
      cancelText = translate('common.cancel'),
      color = 'primary',
      icon = '',
    } = {}) {
      if (this.confirmDialog._resolver) {
        this.confirmDialog._resolver(false)
      }
      return new Promise((resolve) => {
        this.confirmDialog.title = title
        this.confirmDialog.message = message
        this.confirmDialog.confirmText = confirmText
        this.confirmDialog.cancelText = cancelText
        this.confirmDialog.color = color
        this.confirmDialog.icon = icon
        this.confirmDialog._resolver = resolve
        this.confirmDialog.visible = true
      })
    },
    resolveConfirm(accepted) {
      const resolver = this.confirmDialog._resolver
      this.confirmDialog._resolver = null
      this.confirmDialog.visible = false
      if (resolver) {
        resolver(Boolean(accepted))
      }
    },
  },
})
