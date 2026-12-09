import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { SUPPORTED_LOCALES, resolveIntlLocale } from '@/locales'
import { setAppLocale } from '@/plugins/i18n'

export function useLocale() {
  const { locale, t } = useI18n()

  const currentLocale = computed({
    get: () => locale.value,
    set: (val) => {
      setAppLocale(val)
    },
  })

  const currentLocaleInfo = computed(
    () => SUPPORTED_LOCALES.find((item) => item.code === locale.value) || SUPPORTED_LOCALES[0],
  )

  const intlLocale = computed(() => resolveIntlLocale(locale.value))

  const setLocale = (code) => setAppLocale(code)

  const toggleLocale = () => {
    const next = locale.value === 'vi' ? 'en' : 'vi'
    return setAppLocale(next)
  }

  return {
    locale: currentLocale,
    currentLocaleInfo,
    intlLocale,
    supportedLocales: SUPPORTED_LOCALES,
    setLocale,
    toggleLocale,
    t,
  }
}
