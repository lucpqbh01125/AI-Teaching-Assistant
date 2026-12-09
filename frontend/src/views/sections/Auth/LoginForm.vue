<template>
  <form class="form-section" @submit.prevent="handleLogin">
    <h2>{{ t('auth.loginTitle') }}</h2>

    <div v-if="error" class="login-error-banner" role="alert">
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
        @update:model-value="error = ''"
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
        @update:model-value="error = ''"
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
import { reactive, ref, computed, watch, nextTick, onBeforeUnmount } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { APP_ICONS, ROUTES } from '@/constants'
import { useAuthStore } from '@/stores'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'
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

const emailInputRef = ref(null)
const form = reactive({
  email: '',
  password: '',
})
const loading = ref(false)
const error = ref('')
const triedSubmit = ref(false)
let isUnmounted = false

onBeforeUnmount(() => {
  isUnmounted = true
})

const emailPlaceholder = computed(() =>
  !form.email && triedSubmit.value ? t('auth.enterEmailPlaceholder') : t('auth.emailPlaceholder'),
)
const passwordPlaceholder = computed(() =>
  !form.password && triedSubmit.value
    ? t('auth.enterPasswordPlaceholder')
    : t('auth.passwordPlaceholder'),
)

const displayedEmailError = computed(() =>
  !form.email.trim() && triedSubmit.value ? t('auth.enterEmailPlaceholder') : '',
)

const displayedPasswordError = computed(() =>
  !form.password && triedSubmit.value ? t('auth.enterPasswordPlaceholder') : '',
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
  { immediate: true },
)

const handleLogin = async () => {
  if (loading.value) return
  triedSubmit.value = true
  error.value = ''

  if (!form.email.trim() || !form.password) {
    error.value = t('auth.validation.enterBothCredentials')
    return
  }

  loading.value = true
  try {
    await authStore.login({
      username: form.email.trim(),
      password: form.password,
    })
    if (isUnmounted) return
    await router.push({ path: ROUTES.DASHBOARD })
  } catch (err) {
    if (!isCanceledError(err) && !isUnmounted) {
      error.value = extractApiErrorMessage(err, t('auth.validation.invalidCredentials'))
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
  margin: 0 0 1.5rem;
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--color-heading);
}

.login-error-banner {
  margin-bottom: 1rem;
  text-align: center;
  font-size: 0.8125rem;
  color: var(--color-danger-600);
  padding: 0.625rem 0.875rem;
  background-color: var(--color-danger-50);
  border: 1px solid var(--color-danger-200);
  border-left: 3px solid var(--color-danger-600);
  border-radius: var(--radius-sm);
}

.form-fields {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-bottom: 1.25rem;
}
</style>
