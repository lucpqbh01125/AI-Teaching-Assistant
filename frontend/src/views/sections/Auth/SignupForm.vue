<template>
  <form class="form-section" @submit.prevent="handleRegister">
    <h2>{{ t('auth.signupTitle') }}</h2>

    <div class="form-fields">
      <VInput
        v-model="form.fullName"
        type="text"
        size="lg"
        :maxlength="64"
        :icon="APP_ICONS.USER"
        :placeholder="t('auth.fullNamePlaceholder')"
        :error="fullNameError ? t('auth.validation.enterFullName') : ''"
        autocomplete="name"
        @update:model-value="fullNameError = false"
      />

      <VInput
        v-model="form.email"
        type="email"
        size="lg"
        :icon="APP_ICONS.EMAIL"
        :placeholder="t('auth.emailPlaceholder')"
        :error="displayedEmailError"
        autocomplete="email"
        @update:model-value="handleEmailInput"
      />

      <VInput
        v-model="form.password"
        type="password"
        size="lg"
        :maxlength="128"
        :placeholder="t('auth.passwordPlaceholder')"
        :password-toggle="true"
        :show-password-label="t('auth.showPassword')"
        :hide-password-label="t('auth.hidePassword')"
        :error="displayedPasswordError"
        autocomplete="new-password"
        @update:model-value="handlePasswordInput"
        @focus="passwordError = false"
      />

      <VInput
        v-model="form.confirmPassword"
        type="password"
        size="lg"
        :maxlength="128"
        :placeholder="t('auth.confirmPasswordPlaceholder')"
        :password-toggle="true"
        :show-password-label="t('auth.showPassword')"
        :hide-password-label="t('auth.hidePassword')"
        :error="confirmPasswordError ? t('auth.validation.passwordsMismatch') : ''"
        autocomplete="new-password"
        @update:model-value="confirmPasswordError = false"
        @focus="confirmPasswordError = false"
      />
    </div>

    <VButton
      type="submit"
      variant="primary"
      size="lg"
      block
      :loading="loading"
      :label="t('auth.signupButton')"
    />
  </form>
</template>

<script setup>
import { reactive, ref, computed, onBeforeUnmount } from 'vue'
import { useI18n } from 'vue-i18n'
import { AccountApi } from '@/api'
import { APP_ICONS, EMAIL_REGEX, PASSWORD_MIN_LENGTH, PASSWORD_PATTERNS } from '@/constants'
import { useEmailAvailability } from '@/composables'
import ToastService from '@/services/toast.service'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'
import VButton from '@/views/components/VButton/VButton.vue'
import VInput from '@/views/components/VInput/VInput.vue'

const emit = defineEmits(['signup-success'])
const { t } = useI18n()

const { emailError, checkEmail, resetEmailCheck } = useEmailAvailability({ expectExists: false })

const form = reactive({
  fullName: '',
  email: '',
  password: '',
  confirmPassword: '',
})

const loading = ref(false)
const fullNameError = ref(false)
const emailFieldError = ref(false)
const passwordError = ref(false)
const confirmPasswordError = ref(false)
let isUnmounted = false

onBeforeUnmount(() => {
  isUnmounted = true
})

const displayedEmailError = computed(() => {
  if (emailError.value && form.email.length > 0) return emailError.value
  if (emailFieldError.value) return t('auth.validation.invalidEmail')
  return ''
})

const getMissingPasswordKeys = (password) => {
  const missing = []
  if (password.length < PASSWORD_MIN_LENGTH) missing.push('auth.validation.minLength')
  if (!PASSWORD_PATTERNS.UPPERCASE.test(password)) missing.push('auth.validation.uppercase')
  if (!PASSWORD_PATTERNS.LOWERCASE.test(password)) missing.push('auth.validation.lowercase')
  if (!PASSWORD_PATTERNS.NUMBER.test(password)) missing.push('auth.validation.number')
  if (!PASSWORD_PATTERNS.SPECIAL.test(password)) missing.push('auth.validation.specialChar')
  return missing
}

const passwordValidationMessage = computed(() => {
  if (!form.password) return ''
  const missingKeys = getMissingPasswordKeys(form.password)
  if (missingKeys.length === 0) return ''
  return t('auth.validation.passwordMustInclude', {
    missing: missingKeys.map((key) => t(key)).join(', '),
  })
})

const displayedPasswordError = computed(() => {
  if (passwordValidationMessage.value && form.password.length > 0) {
    return passwordValidationMessage.value
  }
  if (passwordError.value) return t('auth.validation.enterPassword')
  return ''
})

const handleEmailInput = () => {
  emailFieldError.value = false
  checkEmail(form.email)
}

const handlePasswordInput = () => {
  passwordError.value = false
  if (form.confirmPassword) {
    confirmPasswordError.value = form.confirmPassword !== form.password
  }
}

const resetForm = () => {
  form.fullName = ''
  form.email = ''
  form.password = ''
  form.confirmPassword = ''
  resetEmailCheck()
}

const handleRegister = async () => {
  if (loading.value) return

  fullNameError.value = false
  emailFieldError.value = false
  passwordError.value = false
  confirmPasswordError.value = false

  let validationMessage = ''

  if (!form.fullName.trim()) {
    fullNameError.value = true
    validationMessage = t('auth.validation.enterFullName')
  } else if (!form.email.trim() || !EMAIL_REGEX.test(form.email.trim())) {
    emailFieldError.value = true
    validationMessage = t('auth.validation.invalidEmail')
  } else if (emailError.value) {
    emailFieldError.value = true
    validationMessage = emailError.value
  } else if (!form.password) {
    passwordError.value = true
    validationMessage = t('auth.validation.enterPassword')
  } else if (passwordValidationMessage.value) {
    passwordError.value = true
    validationMessage = passwordValidationMessage.value
  } else if (form.password !== form.confirmPassword) {
    confirmPasswordError.value = true
    validationMessage = t('auth.validation.passwordsMismatch')
  }

  if (validationMessage) {
    ToastService.error(validationMessage)
    return
  }

  loading.value = true
  try {
    const email = form.email.trim()
    await AccountApi.register(
      {
        name: form.fullName.trim(),
        email,
        password: form.password,
      },
      { silentError: true },
    )
    if (isUnmounted) return

    ToastService.success(t('auth.validation.signupSuccess'))
    emit('signup-success', { email })
    resetForm()
  } catch (err) {
    if (isCanceledError(err) || isUnmounted) return
    if (err?.response?.status === 409) {
      emailFieldError.value = true
      ToastService.error(t('auth.validation.emailExists'))
    } else {
      ToastService.error(extractApiErrorMessage(err, t('auth.validation.signupFailed')))
    }
  } finally {
    if (!isUnmounted) {
      loading.value = false
    }
  }
}
</script>

<style scoped>
.form-section {
  background: var(--color-surface);
  width: 100%;
  flex: 1;
}

.form-section h2 {
  text-align: center;
  margin: 0 0 1.4286rem;
  font-size: 1.7143rem;
  font-weight: 700;
  color: var(--color-slate-900);
}

.form-fields {
  display: flex;
  flex-direction: column;
  gap: 0.9286rem;
  margin-bottom: 1.2857rem;
}
</style>
