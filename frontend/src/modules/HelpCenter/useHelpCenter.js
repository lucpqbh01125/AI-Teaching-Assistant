import { ref, computed, onBeforeUnmount } from 'vue'
import { useI18n } from 'vue-i18n'
import { SupportApi } from '@/api'
import { APP_ICONS, EMAIL_REGEX } from '@/constants'
import ToastService from '@/services/toast.service'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'

/**
 * Single-responsibility composable for Help Center catalog, FAQ search, and contact form.
 */
export function useHelpCenter() {
  const { t } = useI18n()

  const searchQuery = ref('')
  const openFaqIds = ref(new Set(['q1']))
  let isUnmounted = false

  onBeforeUnmount(() => {
    isUnmounted = true
  })

  const popularTopics = computed(() => [
    t('helpCenter.topics.gettingStarted'),
    t('helpCenter.topics.documents'),
    t('helpCenter.topics.calendar'),
    t('helpCenter.topics.security'),
  ])

  const helpCards = computed(() => [
    {
      id: 'getting-started',
      tone: 'blue',
      icon: APP_ICONS.ROCKET,
      title: t('helpCenter.cards.gettingStartedTitle'),
      description: t('helpCenter.cards.gettingStartedDesc'),
    },
    {
      id: 'account',
      tone: 'indigo',
      icon: APP_ICONS.MANAGE_ACCOUNTS,
      title: t('helpCenter.cards.accountTitle'),
      description: t('helpCenter.cards.accountDesc'),
    },
    {
      id: 'faq',
      tone: 'emerald',
      icon: APP_ICONS.BUILD,
      title: t('helpCenter.cards.faqTitle'),
      description: t('helpCenter.cards.faqDesc'),
    },
    {
      id: 'privacy',
      tone: 'amber',
      icon: APP_ICONS.SHIELD,
      title: t('helpCenter.cards.privacyTitle'),
      description: t('helpCenter.cards.privacyDesc'),
    },
    {
      id: 'updates',
      tone: 'purple',
      icon: APP_ICONS.BELL,
      title: t('helpCenter.cards.updatesTitle'),
      description: t('helpCenter.cards.updatesDesc'),
    },
    {
      id: 'report',
      tone: 'rose',
      icon: APP_ICONS.REPORT,
      title: t('helpCenter.cards.reportTitle'),
      description: t('helpCenter.cards.reportDesc'),
    },
  ])

  const faqs = computed(() => [
    {
      id: 'q1',
      question: t('helpCenter.faq.q1'),
      answer: t('helpCenter.faq.a1'),
      isOpen: openFaqIds.value.has('q1'),
    },
    {
      id: 'q2',
      question: t('helpCenter.faq.q2'),
      answer: t('helpCenter.faq.a2'),
      isOpen: openFaqIds.value.has('q2'),
    },
    {
      id: 'q3',
      question: t('helpCenter.faq.q3'),
      answer: t('helpCenter.faq.a3'),
      isOpen: openFaqIds.value.has('q3'),
    },
    {
      id: 'q4',
      question: t('helpCenter.faq.q4'),
      answer: t('helpCenter.faq.a4'),
      isOpen: openFaqIds.value.has('q4'),
    },
    {
      id: 'q5',
      question: t('helpCenter.faq.q5'),
      answer: t('helpCenter.faq.a5'),
      isOpen: openFaqIds.value.has('q5'),
    },
  ])

  const filteredHelpCards = computed(() => {
    const q = String(searchQuery.value ?? '')
      .trim()
      .toLowerCase()
    if (!q) return helpCards.value
    return helpCards.value.filter(
      (card) => card.title.toLowerCase().includes(q) || card.description.toLowerCase().includes(q),
    )
  })

  const filteredFaqs = computed(() => {
    const q = String(searchQuery.value ?? '')
      .trim()
      .toLowerCase()
    if (!q) return faqs.value
    return faqs.value.filter(
      (faq) => faq.question.toLowerCase().includes(q) || faq.answer.toLowerCase().includes(q),
    )
  })

  const toggleFaq = (id) => {
    const next = new Set(openFaqIds.value)
    if (next.has(id)) {
      next.delete(id)
    } else {
      next.add(id)
    }
    openFaqIds.value = next
  }

  const contactForm = ref({
    name: '',
    email: '',
    message: '',
  })
  const submitting = ref(false)

  const submitContactForm = async () => {
    if (submitting.value) return
    const name = String(contactForm.value.name ?? '').trim()
    const email = String(contactForm.value.email ?? '').trim()
    const message = String(contactForm.value.message ?? '').trim()
    if (!name || !email || !message) {
      ToastService.error(t('helpCenter.contact.fillAllFields'))
      return
    }
    if (!EMAIL_REGEX.test(email)) {
      ToastService.error(t('settings.validation.invalidEmail'))
      return
    }

    submitting.value = true
    try {
      await SupportApi.createTicket(
        {
          subject: `Support request from ${name}`,
          category: 'general',
          message: `From: ${name} (${email})\n\n${message}`,
        },
        { silentError: true },
      )
      if (isUnmounted) return
      contactForm.value = { name: '', email: '', message: '' }
      ToastService.success(t('helpCenter.contact.thankYou'))
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        ToastService.error(extractApiErrorMessage(error, t('common.errorOccurred')))
      }
    } finally {
      if (!isUnmounted) {
        submitting.value = false
      }
    }
  }

  return {
    searchQuery,
    popularTopics,
    filteredHelpCards,
    filteredFaqs,
    contactForm,
    submitting,
    toggleFaq,
    submitContactForm,
  }
}
