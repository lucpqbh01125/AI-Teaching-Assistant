export const ROUTES = Object.freeze({
  ROOT: '/',
  AUTH: '/auth',
  DASHBOARD: '/dashboardhome',
  DOCUMENTS: '/documents',
  CALENDAR: '/calendar',
  CHART: '/chart',
  TRASH: '/trash',
  HELP_CENTER: '/helpcenter',
  SETTINGS: '/settings',
  LOGOUT: '/logout',
})

export const ROUTE_NAMES = Object.freeze({
  ROOT: 'root',
  AUTH: 'AuthPage',
  DASHBOARD: 'DashboardPage',
  DOCUMENTS: 'DocumentPage',
  CALENDAR: 'CalendarPage',
  CHART: 'ChartPage',
  TRASH: 'TrashPage',
  HELP_CENTER: 'HelpCenterPage',
  SETTINGS: 'SettingsPage',
  LOGOUT: 'Logout',
  NOT_FOUND: 'NotFoundPage',
})

export const PUBLIC_ROUTES = Object.freeze([ROUTES.AUTH])
