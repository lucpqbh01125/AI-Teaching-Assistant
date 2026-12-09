import { storeToRefs } from 'pinia'
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useChatbotStore } from '@/stores/modules/chatbot'

export function useChatbot() {
  const store = useChatbotStore()
  const { t } = useI18n()
  const { isOpen, messages, isLoadingHistory, isTyping, isClearing, openedAt } = storeToRefs(store)
  const inputMessage = ref('')

  const quickPrompts = computed(() => [
    t('chatbot.quickPrompts.myDocuments'),
    t('chatbot.quickPrompts.upcomingSchedule'),
    t('chatbot.quickPrompts.howCanYouHelp'),
  ])

  async function submitMessage(customText = null) {
    const isCustomString = typeof customText === 'string'
    const text = isCustomString ? customText : String(inputMessage.value ?? '')
    if (!text.trim() || isTyping.value) {
      return false
    }
    if (!isCustomString) {
      inputMessage.value = ''
    }
    await store.sendMessage(text)
    return true
  }

  return {
    isOpen,
    messages,
    isLoadingHistory,
    isTyping,
    isClearing,
    openedAt,
    inputMessage,
    quickPrompts,
    openChat: store.openChat,
    closeChat: store.closeChat,
    toggleChat: store.toggleChat,
    submitMessage,
    clearHistory: store.clearHistory,
  }
}
