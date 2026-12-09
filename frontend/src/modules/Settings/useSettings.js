import { ref, reactive, computed } from 'vue'
import { DashboardApi } from '@/api'
import { EMAIL_REGEX } from '@/constants'
import { getAppLocale, setAppLocale, translate } from '@/plugins/i18n'
import { ProfileMetaStorage } from '@/services/storage.service'
import ToastService from '@/services/toast.service'
import { useAuthStore } from '@/stores'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'
import { logger } from '@/utils/logger'

const DEFAULT_META = Object.freeze({
  role: 'assistant',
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

  const getUserStorageKey = (userData) => userData?.id || userData?.email || authStore.user?.id || 'default'

  const languageDisplayName = computed(() =>
    userProfile.language === 'vi' ? translate('common.vietnamese') : translate('common.english')
  )

  const roleDisplayName = computed(() => {
    const key = `settings.roles.${userProfile.role || 'assistant'}`
    return translate(key)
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
    const savedMeta = ProfileMetaStorage.get(getUserStorageKey(userData))
    const prefs = userData.preferences && typeof userData.preferences === 'object'
      ? userData.preferences
      : {}
    Object.assign(userProfile, {
      ...DEFAULT_META,
      ...savedMeta,
      role: userData.role || savedMeta?.role || DEFAULT_META.role,
      phone: userData.phone ?? savedMeta?.phone ?? '',
      department: userData.department ?? savedMeta?.department ?? '',
      institution: userData.institution ?? savedMeta?.institution ?? '',
      bio: userData.bio ?? savedMeta?.bio ?? '',
      desktopReminders: prefs.desktopReminders ?? savedMeta?.desktopReminders ?? true,
      soundAlerts: prefs.soundAlerts ?? savedMeta?.soundAlerts ?? true,
      weeklyDigest: prefs.weeklyDigest ?? savedMeta?.weeklyDigest ?? false,
      name: userData.name || '',
      email: userData.email || '',
      language: prefs.language || getAppLocale(),
    })
    Object.assign(originalProfile, { ...userProfile })
  }

  const loadWorkspaceStats = async () => {
    try {
      const overview = await DashboardApi.getOverview({ silentError: true })
      workspaceStats.documents = Number(overview?.documents ?? 0)
      workspaceStats.events = Number(overview?.events ?? overview?.events_today ?? 0)
    } catch {
      // Non-blocking decorative stats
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

  const hasChanges = computed(() =>
    Object.keys(userProfile).some((key) => userProfile[key] !== originalProfile[key])
  )

  const validateProfile = () => {
    const name = userProfile.name.trim()
    const email = userProfile.email.trim()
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
        name: userProfile.name.trim(),
        email: userProfile.email.trim(),
        role: userProfile.role,
        phone: userProfile.phone.trim(),
        department: userProfile.department.trim(),
        institution: userProfile.institution.trim(),
        bio: userProfile.bio.trim(),
        preferences,
      })

      setAppLocale(userProfile.language)

      ProfileMetaStorage.set(getUserStorageKey(updatedUser), {
        role: userProfile.role,
        phone: userProfile.phone.trim(),
        department: userProfile.department.trim(),
        institution: userProfile.institution.trim(),
        bio: userProfile.bio.trim(),
        ...preferences,
      })

      loadUserData(updatedUser)
      editMode.personal = false
      editMode.account = false
      ToastService.success(translate('settings.messages.saveSuccess'))
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.error('useSettings', 'Failed to save settings', error)
        ToastService.error(
          extractApiErrorMessage(error, translate('settings.messages.saveFailed'))
        )
      }
    } finally {
      isSaving.value = false
    }
  }

  const resetChanges = () => {
    Object.assign(userProfile, { ...originalProfile })
    editMode.personal = false
    editMode.account = false
  }

  const initSettings = async () => {
    loadWorkspaceStats()
    if (authStore.user) {
      loadUserData(authStore.user)
      return
    }
    isLoading.value = true
    try {
      await authStore.fetchUser()
      if (authStore.user) {
        loadUserData(authStore.user)
      }
    } catch (error) {
      logger.error('useSettings', 'Failed to fetch user profile', error)
    } finally {
      isLoading.value = false
    }
  }

  return {
    userProfile,
    originalProfile,
    editMode,
    workspaceStats,
    isLoading,
    isSaving,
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
