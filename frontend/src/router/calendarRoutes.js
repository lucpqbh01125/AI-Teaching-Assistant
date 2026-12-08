import { APP_ICONS, ROUTE_NAMES, ROUTES } from '@/constants'

export const calendarRoutes = [
  {
    path: ROUTES.CALENDAR,
    name: ROUTE_NAMES.CALENDAR,
    component: () => import('@/views/pages/Calendar/CalendarPage.vue'),
    meta: {
      titleKey: 'routes.calendar',
      layoutClass: 'calendar-layout',
      breadcrumb: [
        { label: 'routes.dashboard', to: ROUTES.DASHBOARD, icon: APP_ICONS.HOME },
        { label: 'routes.calendar' },
      ],
    },
  },
]
