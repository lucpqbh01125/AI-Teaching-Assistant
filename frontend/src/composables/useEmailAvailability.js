import { ref, onUnmounted } from 'vue'
import { AccountApi } from '@/api'
import { EMAIL_REGEX, UI_TIMING } from '@/constants'
import { translate } from '@/plugins/i18n'
import { createDebounce } from '@/utils/debounce'
import { isCanceledError } from '@/utils/error'
import { useAbortController } from './useAbortController'

/**
 * Reusable debounced email existence checker with AbortController cleanup.
 */
export function useEmailAvailability({
  expectExists = false,
  delay = UI_TIMING.EMAIL_CHECK_DEBOUNCE_MS,
} = {}) {
  const emailError = ref('')
  const isChecking = ref(false)
  const { newSignal, abort } = useAbortController({ autoCleanup: false })

  const runCheck = createDebounce(async (email) => {
    const signal = newSignal()
    isChecking.value = true

    try {
      const res = await AccountApi.checkEmail(email, { signal, silentError: true })
      if (signal.aborted) return
      const exists = Boolean(res?.exists)
      if (expectExists && !exists) {
        emailError.value = translate('auth.validation.emailNotFound')
      } else if (!expectExists && exists) {
        emailError.value = translate('auth.validation.emailAlreadyRegistered')
      } else {
        emailError.value = ''
      }
    } catch (error) {
      if (!isCanceledError(error) && !signal.aborted) {
        emailError.value = ''
      }
    } finally {
      if (!signal.aborted) {
        isChecking.value = false
      }
    }
  }, delay)

  const checkEmail = (rawEmail) => {
    const email = (rawEmail || '').trim().toLowerCase()
    emailError.value = ''
    runCheck.cancel()
    abort()
    isChecking.value = false

    if (!email) return
    if (!EMAIL_REGEX.test(email)) {
      emailError.value = translate('auth.validation.invalidEmail')
      return
    }
    runCheck(email)
  }

  const resetEmailCheck = () => {
    runCheck.cancel()
    abort()
    emailError.value = ''
    isChecking.value = false
  }

  onUnmounted(resetEmailCheck)

  return {
    emailError,
    isChecking,
    checkEmail,
    resetEmailCheck,
  }
}
