<template>
  <form class="form-section" @submit.prevent="handleLogin">
    <h2>{{ t('auth.loginTitle') }}</h2>

    <div v-if="error" class="login-error-banner">
      {{ error }}
    </div>

    <div class="form-fields">
      <VInput
        ref="emailInputRef"
        v-model="form.email"
        type="email"
        size="lg"
        :icon="APP_ICONS.EMAIL"
        :placeholder="emailPlaceholder"
        :error="displayedEmailError"
        autocomplete="email"
        @update:model-value="handleEmailInput"
        @enter="handleLogin"
      />

      <VInput
        v-model="form.password"
        type="password"
        size="lg"
        :placeholder="passwordPlaceholder"
        :password-toggle="true"
        :show-password-label="t('auth.showPassword')"
        :hide-password-label="t('auth.hidePassword')"
        :error="displayedPasswordError"
        autocomplete="current-password"
        @enter="handleLogin"
      />
    </div>

    <VButton
      type="submit"
      variant="primary"
      size="lg"
      block
      :loading="loading"
      :label="t('auth.loginButton')"
    />
  </form>
</template>

<script setup>
import { reactive, ref, computed, watch, nextTick } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { APP_ICONS, ROUTES } from '@/constants'
import { useEmailAvailability } from '@/composables'
import { useAuthStore } from '@/stores'
import { extractApiErrorMessage } from '@/utils/error'
import VButton from '@/views/components/VButton/VButton.vue'
import VInput from '@/views/components/VInput/VInput.vue'

const props = defineProps({
  prefilledEmail: {
    type: String,
    default: '',
  },
})

const { t } = useI18n()
const authStore = useAuthStore()
const router = useRouter()
const { emailError, checkEmail } = useEmailAvailability({ expectExists: true })

const emailInputRef = ref(null)
const form = reactive({
  email: '',
  password: '',
})
const loading = ref(false)
const error = ref('')
const triedSubmit = ref(false)

const emailPlaceholder = computed(() =>
  !form.email && triedSubmit.value
    ? t('auth.enterEmailPlaceholder')
    : t('auth.emailPlaceholder')
)
const passwordPlaceholder = computed(() =>
  !form.password && triedSubmit.value
    ? t('auth.enterPasswordPlaceholder')
    : t('auth.passwordPlaceholder')
)

const displayedEmailError = computed(() => {
  if (emailError.value && form.email.length > 0) return emailError.value
  if (!form.email.trim() && triedSubmit.value) return t('auth.enterEmailPlaceholder')
  return ''
})

const displayedPasswordError = computed(() =>
  !form.password && triedSubmit.value ? t('auth.enterPasswordPlaceholder') : ''
)

watch(
  () => props.prefilledEmail,
  async (newEmail) => {
    if (!newEmail) return
    form.email = newEmail
    form.password = ''
    await nextTick()
    emailInputRef.value?.focus()
  },
  { immediate: true }
)

const handleEmailInput = () => {
  error.value = ''
  checkEmail(form.email)
}

const handleLogin = async () => {
  if (loading.value) return
  triedSubmit.value = true
  error.value = ''

  if (!form.email.trim() || !form.password) {
    error.value = t('auth.validation.enterBothCredentials')
    return
  }
  if (emailError.value) {
    error.value = emailError.value
    return
  }

  loading.value = true
  try {
    await authStore.login({
      username: form.email.trim(),
      password: form.password,
    })
    await router.push({ path: ROUTES.DASHBOARD })
  } catch (err) {
    error.value = extractApiErrorMessage(err, t('auth.validation.invalidCredentials'))
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.form-section {
  background: var(--color-white);
  width: 100%;
  flex: 1;
}

.form-section h2 {
  text-align: center;
  margin: 0 0 1.7143rem;
  font-size: 1.7143rem;
  font-weight: 700;
  color: var(--color-slate-900);
}

.login-error-banner {
  margin-bottom: 1rem;
  text-align: center;
  font-size: 0.8571rem;
  color: var(--color-danger-600);
  padding: 0.6429rem 0.8571rem;
  background-color: var(--color-danger-50);
  border: 0.0714rem solid var(--color-danger-200);
  border-left: 0.2143rem solid var(--color-danger-600);
  border-radius: var(--radius-sm, 0.5714rem);
}

.form-fields {
  display: flex;
  flex-direction: column;
  gap: 1.1429rem;
  margin-bottom: 1.4286rem;
}
</style>
