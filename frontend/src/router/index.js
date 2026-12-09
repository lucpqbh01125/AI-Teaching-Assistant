import { nextTick } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'

import { ROUTE_NAMES, ROUTES } from '@/constants'
import { translate } from '@/plugins/i18n'
import { useFeedbackStore } from '@/stores/modules/feedback'
import { useLayoutStore } from '@/stores/modules/layout'
import { useNotificationStore } from '@/stores/modules/notification'
import { authGuard } from './auth.guard'
import { authRoutes } from './authRoutes'
import { calendarRoutes } from './calendarRoutes'
import { dashboardRoutes } from './dashboardRoutes'
import { documentRoutes } from './documentRoutes'
import { profileRoutes } from './profileRoutes'

if (typeof window !== 'undefined') {
  window.history.scrollRestoration = 'manual'
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: ROUTES.ROOT,
      name: ROUTE_NAMES.ROOT,
      redirect: ROUTES.DASHBOARD,
      component: () => import('@/layouts/DashboardLayout.vue'),
      children: [...dashboardRoutes, ...documentRoutes, ...calendarRoutes, ...profileRoutes],
    },
    ...authRoutes,
    {
      path: '/:catchAll(.*)',
      name: ROUTE_NAMES.NOT_FOUND,
      component: () => import('@/views/pages/NotFound/NotFoundPage.vue'),
      meta: { public: true, titleKey: 'routes.notFound' },
    },
  ],
})

router.afterEach((to, _from, failure) => {
  try {
    useLayoutStore().setRouteLoading(false)
  } catch {
    // Store may not be active during isolated router unit tests
  }
  if (failure) {
    return
  }

  // Close transient overlays/dialogs on navigation (including browser Back)
  try {
    const feedbackStore = useFeedbackStore()
    if (feedbackStore.confirmDialog.visible) {
      feedbackStore.resolveConfirm(false)
    }
    const notificationStore = useNotificationStore()
    if (notificationStore.modal?.visible) {
      notificationStore.closeModal()
    }
    useLayoutStore().closeMobileMenu()
  } catch {
    // Store may not be active during isolated router unit tests
  }

  if (typeof document !== 'undefined') {
    const appName = translate('app.name')
    document.title = to.meta?.titleKey ? `${translate(to.meta.titleKey)} | ${appName}` : appName

    nextTick(() => {
      const mainScroll = document.querySelector('.app-content-scroll')
      if (mainScroll) {
        mainScroll.scrollTop = 0
      }
    })
  }
})

router.beforeEach(async (to, _from, next) => {
  try {
    useLayoutStore().setRouteLoading(true)
  } catch {
    // Ignore when Pinia is not mounted
  }
  try {
    const authResult = await authGuard(to)
    if (authResult !== true) {
      return next(authResult)
    }
    return next()
  } catch {
    try {
      useLayoutStore().setRouteLoading(false)
    } catch {
      // Ignore
    }
    return next(false)
  }
})

router.onError(() => {
  try {
    useLayoutStore().setRouteLoading(false)
  } catch {
    // Ignore
  }
})

export default router
