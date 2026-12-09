import { APP_ICONS, ROUTE_NAMES, ROUTES } from '@/constants'

export const dashboardRoutes = [
  {
    path: ROUTES.DASHBOARD,
    name: ROUTE_NAMES.DASHBOARD,
    component: () => import('@/views/pages/Dashboard/DashboardPage.vue'),
    meta: {
      titleKey: 'routes.dashboard',
      breadcrumb: [{ label: 'routes.dashboard', icon: APP_ICONS.HOME }],
    },
  },
  {
    path: ROUTES.TEMPLATES,
    name: ROUTE_NAMES.TEMPLATES,
    component: () => import('@/views/pages/Templates/TemplatesPage.vue'),
    meta: {
      titleKey: 'routes.templates',
      breadcrumb: [
        { label: 'routes.dashboard', to: ROUTES.DASHBOARD, icon: APP_ICONS.HOME },
        { label: 'routes.templates' },
      ],
    },
  },
  {
    path: ROUTES.CHART,
    name: ROUTE_NAMES.CHART,
    component: () => import('@/views/pages/Chart/ChartPage.vue'),
    meta: {
      titleKey: 'routes.chart',
      breadcrumb: [
        { label: 'routes.dashboard', to: ROUTES.DASHBOARD, icon: APP_ICONS.HOME },
        { label: 'routes.chart' },
      ],
    },
  },
]
