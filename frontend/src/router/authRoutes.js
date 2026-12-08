import { ROUTE_NAMES, ROUTES } from '@/constants'
import { useAuthStore } from '@/stores'

export const authRoutes = [
  {
    path: ROUTES.AUTH,
    component: () => import('@/layouts/AuthLayout.vue'),
    meta: { public: true, layout: 'auth' },
    children: [
      {
        path: '',
        name: ROUTE_NAMES.AUTH,
        component: () => import('@/views/pages/Auth/AuthPage.vue'),
        meta: { public: true, titleKey: 'routes.auth' },
      },
    ],
  },
  {
    path: ROUTES.LOGOUT,
    name: ROUTE_NAMES.LOGOUT,
    beforeEnter: () => {
      const authStore = useAuthStore()
      authStore.clearSession()
      return { name: ROUTE_NAMES.AUTH }
    },
  },
]
