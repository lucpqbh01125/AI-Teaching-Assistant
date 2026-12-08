import { nextTick } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'

import { ROUTE_NAMES, ROUTES } from '@/constants'
import { translate } from '@/plugins/i18n'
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
      children: [
        ...dashboardRoutes,
        ...documentRoutes,
        ...calendarRoutes,
        ...profileRoutes,
      ],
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
  if (failure) {
    return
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
    const authResult = await authGuard(to)
    if (authResult !== true) {
      return next(authResult)
    }
    return next()
  } catch {
    return next(false)
  }
})

export default router
