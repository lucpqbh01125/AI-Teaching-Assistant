import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { CalendarApi, DocumentApi, TrashApi } from '@/api'
import { useAbortController } from '@/composables'
import { PAGINATION } from '@/constants'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'
import { buildListParams, normalizeListResponse } from '@/utils/list'
import { logger } from '@/utils/logger'
import { parseToDate } from '@/utils/timezone'
import {
  documentsChartOptions as baseDocumentsChartOptions,
  eventsChartOptions,
  responseChartOptions as baseResponseChartOptions,
} from './chartConfig'
import {
  calculateDocumentStats,
  generateDocumentsChartData,
  generateEventsChartData,
  generateResponseChartData,
} from './chartData'
import { ChartEventHandler } from './chartEvents'
import { generateEventsPeriods, generatePeriods } from './chartUtils'

/**
 * Single-responsibility composable for Statistical / Chart analytics page.
 */
export function useChartPage() {
  const { t, locale } = useI18n()

  const loading = ref(true)
  const eventsData = ref([])
  const documentsData = ref([])
  const activeDocumentsCount = ref(0)
  const responseChartData = ref(null)
  const eventsError = ref('')
  const documentsError = ref('')
  const responseError = ref('')

  const documentsTimeType = ref('week')
  const selectedPeriod = ref('week-0')
  const eventsTimeType = ref('week')
  const eventsSelectedPeriod = ref('week-0')
  const visibleDatasets = ref({
    occurred: true,
    upcoming: true,
  })

  const timeTypeOptions = computed(() => [
    { value: 'week', label: t('chart.week') },
    { value: 'month', label: t('chart.month') },
  ])

  const upcomingEventsCount = computed(() => {
    const now = Date.now()
    return eventsData.value.filter((event) => {
      const parsed = parseToDate(event?.start_time || event?.start)
      return Boolean(parsed) && parsed.getTime() >= now
    }).length
  })

  const responseRatePercent = computed(() => {
    const values = responseChartData.value?.datasets?.[0]?.data
    if (!Array.isArray(values) || values.length < 2) return 0
    const responded = Number(values[0]) || 0
    const pending = Number(values[1]) || 0
    const total = responded + pending
    if (total <= 0) return 0
    return Math.round((responded / total) * 100)
  })

  const availablePeriods = computed(() => {
    void locale.value
    return generatePeriods(documentsTimeType.value)
  })

  const eventsAvailablePeriods = computed(() => {
    void locale.value
    return generateEventsPeriods(eventsTimeType.value)
  })

  const currentPeriodLabel = computed(() => {
    const period = availablePeriods.value.find((p) => p.value === selectedPeriod.value)
    return period
      ? period.label
      : documentsTimeType.value === 'week'
        ? t('chart.thisWeek')
        : t('chart.thisMonth')
  })

  const eventsCurrentPeriodLabel = computed(() => {
    const period = eventsAvailablePeriods.value.find((p) => p.value === eventsSelectedPeriod.value)
    return period
      ? period.label
      : eventsTimeType.value === 'week'
        ? t('chart.thisWeek')
        : t('chart.thisMonth')
  })

  const eventsChartData = computed(() => {
    void locale.value
    return generateEventsChartData(
      eventsData.value,
      eventsTimeType.value,
      eventsAvailablePeriods.value,
      eventsSelectedPeriod.value,
      visibleDatasets.value,
    )
  })

  const localizedResponseChartData = computed(() => {
    if (!responseChartData.value) return null
    return {
      ...responseChartData.value,
      labels: [
        t('chart.datasets.responded'),
        t('chart.datasets.pending'),
        t('chart.datasets.read'),
      ],
    }
  })

  const documentsChartData = computed(() => {
    void locale.value
    return generateDocumentsChartData(
      documentsData.value,
      documentsTimeType.value,
      availablePeriods.value,
      selectedPeriod.value,
    )
  })

  const hasEventsChartData = computed(() =>
    Boolean(
      eventsChartData.value?.datasets?.some(
        (ds) => Array.isArray(ds?.data) && ds.data.some((value) => Number(value) > 0),
      ),
    ),
  )

  const hasResponseChartData = computed(() => {
    const values = localizedResponseChartData.value?.datasets?.[0]?.data
    return Array.isArray(values) && values.some((value) => Number(value) > 0)
  })

  const hasDocumentsChartData = computed(() =>
    Boolean(
      documentsChartData.value?.datasets?.some(
        (ds) => Array.isArray(ds?.data) && ds.data.some((value) => Number(value) > 0),
      ),
    ),
  )

  const documentStats = computed(() =>
    calculateDocumentStats(
      documentsData.value,
      availablePeriods.value,
      selectedPeriod.value,
      documentsTimeType.value,
    ),
  )

  const eventsChartOptionsWithHandler = computed(() => {
    void locale.value
    return {
      ...eventsChartOptions,
      plugins: {
        ...eventsChartOptions.plugins,
        legend: {
          ...eventsChartOptions.plugins.legend,
          onClick(_e, legendItem) {
            const index = legendItem.datasetIndex
            const chart = this.chart
            const meta = chart.getDatasetMeta(index)
            meta.hidden = meta.hidden === null ? !chart.data.datasets[index].hidden : null
            const datasetKeys = ['occurred', 'upcoming']
            if (datasetKeys[index]) {
              visibleDatasets.value[datasetKeys[index]] = !meta.hidden
            }
            chart.update()
          },
        },
      },
    }
  })

  const documentsChartOptions = computed(() => {
    void locale.value
    return { ...baseDocumentsChartOptions }
  })

  const responseChartOptions = computed(() => {
    void locale.value
    return { ...baseResponseChartOptions }
  })

  const onEventsTimeTypeChange = () => {
    eventsSelectedPeriod.value = eventsTimeType.value === 'week' ? 'week-0' : 'month-0'
  }

  const onDocumentsTimeTypeChange = () => {
    selectedPeriod.value = documentsTimeType.value === 'week' ? 'week-0' : 'month-0'
  }

  const { newSignal, abort } = useAbortController({ autoCleanup: false })
  let eventHandler = null

  const refreshData = async () => {
    const signal = newSignal()
    loading.value = true
    eventsError.value = ''
    documentsError.value = ''
    responseError.value = ''

    try {
      const [eventsRes, activeDocsRes, trashDocsRes, responseRes] = await Promise.allSettled([
        CalendarApi.getList({ limit: PAGINATION.EVENT_LIMIT }, { signal, silentError: true }),
        DocumentApi.getList(buildListParams({ folder_id: 'all' }), { signal, silentError: true }),
        TrashApi.getDocuments(buildListParams(), { signal, silentError: true }),
        generateResponseChartData({ signal }),
      ])

      if (signal.aborted) {
        return
      }

      if (eventsRes.status === 'fulfilled') {
        try {
          eventsData.value = normalizeListResponse(eventsRes.value).items
        } catch (err) {
          eventsData.value = []
          eventsError.value = extractApiErrorMessage(err, t('errors.loadFailed'))
        }
      } else if (!isCanceledError(eventsRes.reason)) {
        eventsData.value = []
        eventsError.value = extractApiErrorMessage(eventsRes.reason, t('errors.loadFailed'))
      }

      let activeDocs = []
      let trashDocs = []
      let docErr = null
      if (activeDocsRes.status === 'fulfilled') {
        try {
          activeDocs = normalizeListResponse(activeDocsRes.value).items
        } catch (err) {
          docErr = err
        }
      } else if (!isCanceledError(activeDocsRes.reason)) {
        docErr = activeDocsRes.reason
      }

      if (trashDocsRes.status === 'fulfilled') {
        try {
          trashDocs = normalizeListResponse(trashDocsRes.value).items
        } catch (err) {
          docErr = docErr || err
        }
      } else if (!isCanceledError(trashDocsRes.reason)) {
        docErr = docErr || trashDocsRes.reason
      }

      if (docErr) {
        documentsError.value = extractApiErrorMessage(docErr, t('errors.loadFailed'))
      }
      activeDocumentsCount.value = activeDocs.length
      documentsData.value = [...activeDocs, ...trashDocs]

      if (responseRes.status === 'fulfilled') {
        responseChartData.value = responseRes.value
      } else if (!isCanceledError(responseRes.reason)) {
        responseChartData.value = null
        responseError.value = extractApiErrorMessage(responseRes.reason, t('errors.loadFailed'))
      }
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.error('useChartPage', 'Failed to refresh chart data', error)
      }
    } finally {
      if (!signal.aborted) {
        loading.value = false
      }
    }
  }

  onMounted(async () => {
    eventHandler = new ChartEventHandler(refreshData)
    eventHandler.registerEventListeners()
    await refreshData()
  })

  onUnmounted(() => {
    abort()
    if (eventHandler) {
      eventHandler.unregisterEventListeners()
      eventHandler = null
    }
  })

  return {
    loading,
    eventsError,
    documentsError,
    responseError,
    eventsData,
    documentsData,
    activeDocumentsCount,
    documentsTimeType,
    selectedPeriod,
    eventsTimeType,
    eventsSelectedPeriod,
    timeTypeOptions,
    upcomingEventsCount,
    responseRatePercent,
    availablePeriods,
    eventsAvailablePeriods,
    currentPeriodLabel,
    eventsCurrentPeriodLabel,
    eventsChartData,
    localizedResponseChartData,
    documentsChartData,
    hasEventsChartData,
    hasResponseChartData,
    hasDocumentsChartData,
    documentStats,
    eventsChartOptionsWithHandler,
    documentsChartOptions,
    responseChartOptions,
    refreshData,
    onEventsTimeTypeChange,
    onDocumentsTimeTypeChange,
  }
}
