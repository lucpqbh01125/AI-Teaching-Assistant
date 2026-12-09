import { APP_ICONS } from '@/assets/icons'
import { ROUTES } from './routes'

export const SIDEBAR_ITEMS_TOP = Object.freeze([
  { id: 'home', labelKey: 'nav.home', icon: APP_ICONS.HOME, route: ROUTES.DASHBOARD },
  {
    id: 'documents',
    labelKey: 'nav.documents',
    icon: APP_ICONS.DOCUMENTS,
    route: ROUTES.DOCUMENTS,
  },
  { id: 'calendar', labelKey: 'nav.calendar', icon: APP_ICONS.CALENDAR, route: ROUTES.CALENDAR },
  {
    id: 'templates',
    labelKey: 'nav.templates',
    icon: APP_ICONS.TEMPLATES,
    route: ROUTES.TEMPLATES,
  },
  { id: 'chart', labelKey: 'nav.chart', icon: APP_ICONS.CHART, route: ROUTES.CHART },
])

export const SIDEBAR_ITEMS_BOTTOM = Object.freeze([
  { id: 'trash', labelKey: 'nav.trash', icon: APP_ICONS.TRASH, route: ROUTES.TRASH },
  { id: 'help', labelKey: 'nav.help', icon: APP_ICONS.HELP, route: ROUTES.HELP_CENTER },
  { id: 'settings', labelKey: 'nav.settings', icon: APP_ICONS.SETTINGS, route: ROUTES.SETTINGS },
  { id: 'logout', labelKey: 'nav.logout', icon: APP_ICONS.LOGOUT, action: 'logout' },
])

export const UI_BREAKPOINTS = Object.freeze({
  MOBILE: 768,
  TABLET: 1024,
})
