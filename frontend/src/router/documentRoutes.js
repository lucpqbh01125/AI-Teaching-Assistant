import { APP_ICONS, ROUTE_NAMES, ROUTES } from '@/constants'

export const documentRoutes = [
  {
    path: ROUTES.DOCUMENTS,
    name: ROUTE_NAMES.DOCUMENTS,
    component: () => import('@/views/pages/Documents/DocumentPage.vue'),
    meta: {
      titleKey: 'routes.documents',
      breadcrumb: [
        { label: 'routes.dashboard', to: ROUTES.DASHBOARD, icon: APP_ICONS.HOME },
        { label: 'routes.documents', to: ROUTES.DOCUMENTS },
      ],
    },
  },
  {
    path: ROUTES.TRASH,
    name: ROUTE_NAMES.TRASH,
    component: () => import('@/views/pages/Trash/TrashPage.vue'),
    meta: {
      titleKey: 'routes.trash',
      breadcrumb: [
        { label: 'routes.dashboard', to: ROUTES.DASHBOARD, icon: APP_ICONS.HOME },
        { label: 'routes.documents', to: ROUTES.DOCUMENTS },
        { label: 'routes.trash' },
      ],
    },
  },
]
