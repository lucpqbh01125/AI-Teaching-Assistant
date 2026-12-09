import { defineStore } from 'pinia'
import { PreferenceStorage } from '@/services/storage.service'

/**
 * Dedicated shell layout store (ISP — separated from toast & dialog feedback).
 */
export const useLayoutStore = defineStore('layout', {
  state: () => ({
    sidebarCollapsed: PreferenceStorage.getSidebarCollapsed(),
    mobileMenuOpen: false,
    dynamicBreadcrumbs: [],
    isRouteLoading: false,
  }),
  actions: {
    setSidebarCollapsed(collapsed) {
      this.sidebarCollapsed = Boolean(collapsed)
      PreferenceStorage.setSidebarCollapsed(this.sidebarCollapsed)
    },
    toggleSidebar() {
      this.setSidebarCollapsed(!this.sidebarCollapsed)
    },
    setMobileMenuOpen(open) {
      this.mobileMenuOpen = Boolean(open)
    },
    toggleMobileMenu() {
      this.mobileMenuOpen = !this.mobileMenuOpen
    },
    closeMobileMenu() {
      this.mobileMenuOpen = false
    },
    setDynamicBreadcrumbs(items = []) {
      this.dynamicBreadcrumbs = Array.isArray(items) ? items : []
    },
    clearDynamicBreadcrumbs() {
      this.dynamicBreadcrumbs = []
    },
    setRouteLoading(loading) {
      this.isRouteLoading = Boolean(loading)
    },
  },
})
