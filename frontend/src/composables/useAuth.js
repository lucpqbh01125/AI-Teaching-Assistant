import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores'
import { translate } from '@/plugins/i18n'
import ConfirmService from '@/services/confirm.service'
import { APP_ICONS, ROUTE_NAMES } from '@/constants'
import { logger } from '@/utils/logger'

export function useAuth() {
  const authStore = useAuthStore()
  const router = useRouter()

  const username = computed(() => authStore.user?.name || translate('app.userFallback'))

  const loadUserProfile = async () => {
    if (authStore.user || !authStore.isAuthenticated) return authStore.user
    try {
      return await authStore.fetchUser()
    } catch (error) {
      logger.error('useAuth', 'Failed to load user profile', error)
      return null
    }
  }

  const logoutWithConfirm = async () => {
    const confirmed = await ConfirmService.danger({
      title: translate('auth.logoutConfirmTitle'),
      message: translate('auth.logoutConfirmMessage'),
      confirmText: translate('nav.logout'),
      cancelText: translate('common.cancel'),
      icon: APP_ICONS.LOGOUT,
    })
    if (!confirmed) return false

    authStore.clearSession()
    await router.push({ name: ROUTE_NAMES.AUTH })
    return true
  }

  return {
    authStore,
    username,
    loadUserProfile,
    logoutWithConfirm,
  }
}
