import { APP_ICONS, ROUTE_NAMES, ROUTES } from '@/constants'

export const profileRoutes = [
  {
    path: ROUTES.SETTINGS,
    name: ROUTE_NAMES.SETTINGS,
    component: () => import('@/views/pages/Settings/SettingsPage.vue'),
    meta: {
      titleKey: 'routes.settings',
      breadcrumb: [
        { label: 'routes.dashboard', to: ROUTES.DASHBOARD, icon: APP_ICONS.HOME },
        { label: 'routes.settings' },
      ],
    },
  },
  {
    path: ROUTES.HELP_CENTER,
    name: ROUTE_NAMES.HELP_CENTER,
    component: () => import('@/views/pages/HelpCenter/HelpCenterPage.vue'),
    meta: {
      titleKey: 'routes.helpCenter',
      breadcrumb: [
        { label: 'routes.dashboard', to: ROUTES.DASHBOARD, icon: APP_ICONS.HOME },
        { label: 'routes.helpCenter' },
      ],
    },
  },
]
