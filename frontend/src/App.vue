<script setup>
import { onMounted, onUnmounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { APP_DOM_EVENTS, ROUTE_NAMES, STORAGE_KEYS } from '@/constants'
import { TokenStorage } from '@/services/storage.service'
import {
  useAuthStore,
  useChatbotStore,
  useFeedbackStore,
  useNotificationStore,
  useThemeStore,
} from '@/stores'
import VButton from '@/views/components/VButton/VButton.vue'
import VConfirmDialog from '@/views/components/VConfirmDialog/VConfirmDialog.vue'

const { t } = useI18n()
const feedbackStore = useFeedbackStore()
const authStore = useAuthStore()
const notificationStore = useNotificationStore()
const chatbotStore = useChatbotStore()
const themeStore = useThemeStore()
const router = useRouter()

function handleUnauthorized() {
  authStore.clearSession()
  if (router.currentRoute.value.name !== ROUTE_NAMES.AUTH) {
    router.push({ name: ROUTE_NAMES.AUTH })
  }
}

function handleTokenRefreshed() {
  const accessToken = TokenStorage.get()
  const refreshToken = TokenStorage.getRefresh()
  if (typeof accessToken === 'string' && accessToken.trim() !== '') {
    authStore.setJwt(accessToken, refreshToken)
  }
}

function handleStorageSync(event) {
  // Handle localStorage.clear() from another tab (event.key === null)
  if (event.key === null) {
    if (!TokenStorage.get() && authStore.jwt) {
      handleUnauthorized()
    }
    return
  }

  if (event.key === STORAGE_KEYS.JWT_TOKEN) {
    if (!event.newValue && authStore.jwt) {
      handleUnauthorized()
      return
    }
    if (event.newValue && event.newValue !== authStore.jwt) {
      // Sync refreshed token or account switch from another tab cleanly
      notificationStore.reset()
      chatbotStore.reset()
      authStore.setJwt(event.newValue, TokenStorage.getRefresh())
      void authStore.fetchUser().catch(() => {})
    }
  }
}

onMounted(() => {
  themeStore.setTheme(themeStore.theme)
  window.addEventListener(APP_DOM_EVENTS.AUTH_UNAUTHORIZED, handleUnauthorized)
  window.addEventListener(APP_DOM_EVENTS.AUTH_TOKEN_REFRESHED, handleTokenRefreshed)
  window.addEventListener('storage', handleStorageSync)
})

onUnmounted(() => {
  window.removeEventListener(APP_DOM_EVENTS.AUTH_UNAUTHORIZED, handleUnauthorized)
  window.removeEventListener(APP_DOM_EVENTS.AUTH_TOKEN_REFRESHED, handleTokenRefreshed)
  window.removeEventListener('storage', handleStorageSync)
})
</script>

<template>
  <v-app class="app-root">
    <router-view />

    <v-snackbar
      v-model="feedbackStore.snackbar.visible"
      :color="feedbackStore.snackbar.color"
      :timeout="feedbackStore.snackbar.timeout"
      location="top right"
    >
      {{ feedbackStore.snackbar.message }}
      <template #actions>
        <VButton
          variant="ghost"
          size="xs"
          class="app-snackbar-close"
          :label="t('common.close')"
          @click="feedbackStore.snackbar.visible = false"
        />
      </template>
    </v-snackbar>

    <VConfirmDialog
      :model-value="feedbackStore.confirmDialog.visible"
      :title="feedbackStore.confirmDialog.title"
      :message="feedbackStore.confirmDialog.message"
      :confirm-text="feedbackStore.confirmDialog.confirmText"
      :cancel-text="feedbackStore.confirmDialog.cancelText"
      :variant="feedbackStore.confirmDialog.color"
      :icon="feedbackStore.confirmDialog.icon"
      @confirm="feedbackStore.resolveConfirm(true)"
      @cancel="feedbackStore.resolveConfirm(false)"
    />
  </v-app>
</template>

<style scoped>
.app-root {
  min-height: 100dvh;
  background: var(--color-bg);
  color: var(--color-text);
}

.app-snackbar-close {
  color: var(--color-white);
}

.app-snackbar-close:hover {
  background: var(--color-surface-alpha-16);
  color: var(--color-white);
}
</style>
