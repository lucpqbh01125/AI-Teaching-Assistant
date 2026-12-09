import { computed, ref, watch, nextTick } from 'vue'
import { Chart } from 'chart.js'
import { useResponsive } from './useResponsive'

const refreshChartInstances = async () => {
  await nextTick()
  const canvases = document.querySelectorAll('.chart-container canvas')
  canvases.forEach((canvas) => {
    const chart = Chart.getChart(canvas)
    if (chart && typeof chart.resize === 'function') {
      chart.resize()
    }
  })
}

export function useUI() {
  const responsive = useResponsive()
  const isVisible = ref(false)
  const showDropdown = ref(false)
  const timeFilter = ref('daily')
  const isResizing = ref(false)

  const screenSize = computed(() => ({
    width: responsive.width.value,
    height: responsive.height.value,
    isMobile: responsive.isMobile.value,
    isTablet: responsive.isTablet.value,
    isDesktop: responsive.isDesktop.value,
  }))

  watch(
    () => [responsive.isMobile.value, responsive.isTablet.value],
    async () => {
      isResizing.value = true
      await refreshChartInstances()
      isResizing.value = false
    },
  )

  const toggleDropdown = () => {
    showDropdown.value = !showDropdown.value
  }

  const setVisible = (visible) => {
    isVisible.value = Boolean(visible)
  }

  return {
    isVisible,
    showDropdown,
    timeFilter,
    screenSize,
    isResizing,
    toggleDropdown,
    setVisible,
    refreshChartAndCalendar: refreshChartInstances,
  }
}
