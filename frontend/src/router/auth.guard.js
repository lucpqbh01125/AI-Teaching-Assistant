import { PUBLIC_ROUTES, ROUTE_NAMES, ROUTES } from '@/constants'
import { useAuthStore } from '@/stores'

export async function authGuard(to) {
  const authStore = useAuthStore()
  const isAuthenticated = authStore.isAuthenticated
  const isPublic = Boolean(to.meta?.public) || PUBLIC_ROUTES.includes(to.path)

  if (!isAuthenticated && authStore.jwt) {
    authStore.clearSession()
  }

  if (!isAuthenticated) {
    if (isPublic) {
      return true
    }
    return { name: ROUTE_NAMES.AUTH }
  }

  if (to.path === ROUTES.AUTH || to.name === ROUTE_NAMES.AUTH) {
    return { name: ROUTE_NAMES.DASHBOARD }
  }

  return true
}
