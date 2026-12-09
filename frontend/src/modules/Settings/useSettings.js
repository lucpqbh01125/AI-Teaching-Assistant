import { ref, reactive, computed, onBeforeUnmount } from 'vue'
import { DashboardApi } from '@/api'
import { useAbortController } from '@/composables'
import { EMAIL_REGEX } from '@/constants'
import i18n, { getAppLocale, setAppLocale, translate } from '@/plugins/i18n'
import ToastService from '@/services/toast.service'
import { useAuthStore } from '@/stores'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'
import { parseStrictNonNegativeNumber } from '@/utils/list'
import { logger } from '@/utils/logger'

const KNOWN_ROLES = new Set(['lecturer', 'assistant', 'student', 'researcher'])

const DEFAULT_META = Object.freeze({
  role: 'lecturer',
  phone: '',
  department: '',
  institution: '',
  bio: '',
  desktopReminders: true,
  soundAlerts: true,
  weeklyDigest: false,
})

export function useSettings() {
  const authStore = useAuthStore()

  const userProfile = reactive({
    name: '',
    email: '',
    language: getAppLocale(),
    ...DEFAULT_META,
  })

  const originalProfile = reactive({})
  const editMode = reactive({
    personal: false,
    account: false,
  })

  const workspaceStats = reactive({
    documents: 0,
    events: 0,
  })

  const isLoading = ref(false)
  const isSaving = ref(false)
  const isInitialized = ref(false)
  const loadError = ref('')
  let isUnmounted = false
  const { newSignal, abort } = useAbortController({ autoCleanup: false })

  onBeforeUnmount(() => {
    isUnmounted = true
    abort()
  })

  const languageDisplayName = computed(() =>
    userProfile.language === 'vi' ? translate('common.vietnamese') : translate('common.english'),
  )

  const roleDisplayName = computed(() => {
    const rawRole = String(userProfile.role || DEFAULT_META.role).trim()
    const normalized = rawRole.toLowerCase()
    const key = `settings.roles.${normalized}`
    return i18n.global.te(key) ? translate(key) : rawRole
  })

  const profileCompleteness = computed(() => {
    const tracked = [
      userProfile.name,
      userProfile.email,
      userProfile.role,
      userProfile.phone,
      userProfile.department,
      userProfile.institution,
      userProfile.bio,
    ]
    const filled = tracked.filter((val) => String(val || '').trim().length > 0).length
    return Math.round((filled / tracked.length) * 100)
  })

  const loadUserData = (userData) => {
    if (!userData) return
    const prefs =
      userData.preferences && typeof userData.preferences === 'object' ? userData.preferences : {}
    const rawRole = String(userData.role || DEFAULT_META.role).trim()
    const normalizedRole = KNOWN_ROLES.has(rawRole.toLowerCase())
      ? rawRole.toLowerCase()
      : rawRole || DEFAULT_META.role

    Object.assign(userProfile, {
      ...DEFAULT_META,
      role: normalizedRole,
      phone: userData.phone ?? '',
      department: userData.department ?? '',
      institution: userData.institution ?? '',
      bio: userData.bio ?? '',
      desktopReminders: prefs.desktopReminders ?? true,
      soundAlerts: prefs.soundAlerts ?? true,
      weeklyDigest: prefs.weeklyDigest ?? false,
      name: userData.name || '',
      email: userData.email || '',
      language: prefs.language || getAppLocale(),
    })
    Object.assign(originalProfile, { ...userProfile })
    isInitialized.value = true
  }

  const loadWorkspaceStats = async () => {
    const signal = newSignal()
    try {
      const overview = await DashboardApi.getOverview({ signal, silentError: true })
      if (signal.aborted || isUnmounted) return
      if (overview && typeof overview === 'object' && !Array.isArray(overview)) {
        const docsCount = parseStrictNonNegativeNumber(overview.documents)
        const eventsCount = parseStrictNonNegativeNumber(overview.events ?? overview.events_today)
        if (docsCount !== null) workspaceStats.documents = docsCount
        if (eventsCount !== null) workspaceStats.events = eventsCount
      }
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.warn('useSettings', 'Workspace stats unavailable', error)
      }
    }
  }

  const toggleEditProfile = () => {
    const next = !(editMode.personal && editMode.account)
    editMode.personal = next
    editMode.account = next
  }

  const toggleEditField = (section) => {
    if (section in editMode) {
      editMode[section] = !editMode[section]
    }
  }

  const hasChanges = computed(() => {
    if (!isInitialized.value) return false
    return Object.keys(userProfile).some((key) => userProfile[key] !== originalProfile[key])
  })

  const validateProfile = () => {
    const name = String(userProfile.name ?? '').trim()
    const email = String(userProfile.email ?? '').trim()
    if (!name) {
      ToastService.error(translate('settings.validation.nameRequired'))
      return false
    }
    if (!email || !EMAIL_REGEX.test(email)) {
      ToastService.error(translate('settings.validation.invalidEmail'))
      return false
    }
    return true
  }

  const saveSettings = async () => {
    if (isSaving.value) return
    if (!validateProfile()) return

    isSaving.value = true
    try {
      const preferences = {
        desktopReminders: Boolean(userProfile.desktopReminders),
        soundAlerts: Boolean(userProfile.soundAlerts),
        weeklyDigest: Boolean(userProfile.weeklyDigest),
        language: userProfile.language,
      }
      const updatedUser = await authStore.updateUser({
        name: String(userProfile.name ?? '').trim(),
        email: String(userProfile.email ?? '').trim(),
        role: userProfile.role,
        phone: String(userProfile.phone ?? '').trim(),
        department: String(userProfile.department ?? '').trim(),
        institution: String(userProfile.institution ?? '').trim(),
        bio: String(userProfile.bio ?? '').trim(),
        preferences,
      })
      if (isUnmounted) return

      setAppLocale(userProfile.language)

      loadUserData(updatedUser)
      editMode.personal = false
      editMode.account = false
      ToastService.success(translate('settings.messages.saveSuccess'))
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        logger.error('useSettings', 'Failed to save settings', error)
        ToastService.error(extractApiErrorMessage(error, translate('settings.messages.saveFailed')))
      }
    } finally {
      if (!isUnmounted) {
        isSaving.value = false
      }
    }
  }

  const resetChanges = () => {
    Object.assign(userProfile, { ...originalProfile })
    editMode.personal = false
    editMode.account = false
  }

  const initSettings = async () => {
    loadError.value = ''
    loadWorkspaceStats()
    if (authStore.user) {
      loadUserData(authStore.user)
      return
    }
    isLoading.value = true
    try {
      await authStore.fetchUser()
      if (isUnmounted) return
      if (authStore.user) {
        loadUserData(authStore.user)
      }
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        logger.error('useSettings', 'Failed to fetch user profile', error)
        loadError.value = extractApiErrorMessage(error, translate('errors.loadFailed'))
      }
    } finally {
      if (!isUnmounted) {
        isLoading.value = false
      }
    }
  }

  return {
    userProfile,
    originalProfile,
    editMode,
    workspaceStats,
    isLoading,
    isSaving,
    loadError,
    languageDisplayName,
    roleDisplayName,
    profileCompleteness,
    hasChanges,
    loadUserData,
    toggleEditProfile,
    toggleEditField,
    saveSettings,
    resetChanges,
    initSettings,
  }
}
