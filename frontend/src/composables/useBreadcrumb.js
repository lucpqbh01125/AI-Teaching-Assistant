import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute, useRouter } from 'vue-router'
import { APP_ICONS, ROUTES } from '@/constants'
import { useLayoutStore } from '@/stores/modules/layout'

/**
 * Dynamic Foxgo-style breadcrumb composable.
 * Combines route.meta.breadcrumb definitions with optional runtime crumbs
 * (e.g. active folder path inside Documents) and resolves clickable targets.
 */
export function useBreadcrumb() {
  const route = useRoute()
  const router = useRouter()
  const layoutStore = useLayoutStore()
  const { t, te } = useI18n()

  const translateLabel = (rawLabel) => {
    if (!rawLabel) return ''
    return te(rawLabel) ? t(rawLabel) : rawLabel
  }

  const resolveCrumbTo = (to) => {
    if (!to) return null
    if (typeof to === 'string') return to

    if (typeof to === 'object') {
      let params = {}
      if (Array.isArray(to.params)) {
        to.params.forEach((paramKey) => {
          params[paramKey] = route.params[paramKey]
        })
      } else if (to.params && typeof to.params === 'object') {
        params = to.params
      }

      try {
        return router.resolve({ ...to, params }).fullPath
      } catch {
        return to
      }
    }

    return null
  }

  const breadcrumbs = computed(() => {
    const rawMeta =
      typeof route.meta?.breadcrumb === 'function'
        ? route.meta.breadcrumb(route)
        : route.meta?.breadcrumb

    const baseCrumbs = Array.isArray(rawMeta)
      ? rawMeta.map((item) => ({
          label: translateLabel(item.label),
          to: resolveCrumbTo(item.to),
          icon: item.icon || '',
          onClick: item.onClick || null,
        }))
      : [{ label: t('routes.dashboard'), to: ROUTES.DASHBOARD, icon: APP_ICONS.HOME }]

    const dynamicCrumbs = Array.isArray(layoutStore.dynamicBreadcrumbs)
      ? layoutStore.dynamicBreadcrumbs.map((item) => ({
          label: item.rawLabel ? item.rawLabel : translateLabel(item.label),
          to: resolveCrumbTo(item.to),
          icon: item.icon || '',
          onClick: item.onClick || null,
        }))
      : []

    return [...baseCrumbs, ...dynamicCrumbs]
  })

  const setDynamicBreadcrumbs = (items = []) => {
    layoutStore.setDynamicBreadcrumbs(items)
  }

  const clearDynamicBreadcrumbs = () => {
    layoutStore.clearDynamicBreadcrumbs()
  }

  return {
    breadcrumbs,
    setDynamicBreadcrumbs,
    clearDynamicBreadcrumbs,
  }
}
