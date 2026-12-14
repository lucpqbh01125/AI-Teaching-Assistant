import { defineStore } from 'pinia'
import { ref } from 'vue'

import ChatbotApi from '@/api/Chatbot'
import { useListQuery } from '@/composables/useListQuery'
import { PAGINATION } from '@/constants'
import { CHAT_ROLE, createLocalMessage, normalizeChatMessage } from '@/modules/Chatbot'
import { translate } from '@/plugins/i18n'
import ToastService from '@/services/toast.service'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'
import { createInvalidResponseError } from '@/utils/list'
import { logger } from '@/utils/logger'

export const useChatbotStore = defineStore('chatbot', () => {
  const isOpen = ref(false)
  const isTyping = ref(false)
  const isClearing = ref(false)
  const hasLoadedHistory = ref(false)
  const openedAt = ref(0)
  let sendAbortController = null
  let sessionEpoch = 0

  const historyList = useListQuery({
    fetcher: (params, options) => ChatbotApi.getHistory(params, options),
    limit: PAGINATION.CHATBOT_HISTORY_LIMIT,
    mapItem: normalizeChatMessage,
    onError: (error) => {
      logger.error('chatbotStore', 'Failed to load chat history', error)
    },
  })

  const messages = historyList.items
  const isLoadingHistory = historyList.loading

  function ensureGreeting() {
    if (messages.value.length === 0) {
      messages.value = [
        createLocalMessage({
          role: CHAT_ROLE.AI,
          content: translate('chatbot.greeting'),
        }),
      ]
    }
  }

  async function fetchHistory() {
    const result = await historyList.fetch()
    if (result) {
      hasLoadedHistory.value = true
    }
    ensureGreeting()
  }

  async function openChat() {
    isOpen.value = true
    if (!openedAt.value) {
      openedAt.value = Date.now()
    }
    if (!hasLoadedHistory.value) {
      await fetchHistory()
    } else {
      ensureGreeting()
    }
  }

  function closeChat() {
    isOpen.value = false
  }

  async function toggleChat() {
    if (isOpen.value) {
      closeChat()
    } else {
      await openChat()
    }
  }

  async function sendMessage(rawContent) {
    const content = String(rawContent || '').trim()
    if (!content || isTyping.value) {
      return
    }

    const activeEpoch = sessionEpoch
    sendAbortController?.abort()
    sendAbortController = new AbortController()
    const { signal } = sendAbortController

    const optimisticUserMsg = createLocalMessage({
      role: CHAT_ROLE.USER,
      content,
    })
    messages.value.push(optimisticUserMsg)
    isTyping.value = true

    try {
      const res = await ChatbotApi.sendMessage({ content }, { signal, silentError: true })
      if (signal.aborted || activeEpoch !== sessionEpoch) {
        return
      }
      if (!res || typeof res !== 'object' || Array.isArray(res)) {
        throw createInvalidResponseError('Invalid chatbot reply payload')
      }
      const savedUser = normalizeChatMessage(res.user_message)
      const savedAi = normalizeChatMessage(res.assistant_message)
      if (!savedAi) {
        throw createInvalidResponseError('Missing assistant_message in chatbot reply')
      }

      if (savedUser) {
        const idx = messages.value.findIndex((m) => String(m.id) === String(optimisticUserMsg.id))
        if (idx !== -1) {
          messages.value[idx] = savedUser
        }
      }

      messages.value.push({
        ...savedAi,
        sources: Array.isArray(res.sources) ? res.sources : [],
      })
    } catch (error) {
      if (!isCanceledError(error) && activeEpoch === sessionEpoch) {
        logger.error('chatbotStore', 'Failed to send chat message', error)
        const errorMessage = extractApiErrorMessage(error, translate('chatbot.connectError'))
        messages.value.push({
          ...createLocalMessage({
            role: CHAT_ROLE.AI,
            content: errorMessage,
          }),
          isError: true,
        })
      }
    } finally {
      if (activeEpoch === sessionEpoch) {
        isTyping.value = false
      }
    }
  }

  let clearAbortController = null

  async function clearHistory() {
    if (isClearing.value) return
    const activeEpoch = sessionEpoch
    clearAbortController?.abort()
    clearAbortController = new AbortController()
    isClearing.value = true
    try {
      await ChatbotApi.clearHistory({
        silentError: true,
        signal: clearAbortController.signal,
      })
      if (activeEpoch !== sessionEpoch) return
      messages.value = []
      ensureGreeting()
      ToastService.success(translate('chatbot.clearSuccess'))
    } catch (error) {
      if (!isCanceledError(error) && activeEpoch === sessionEpoch) {
        logger.error('chatbotStore', 'Failed to clear chat history', error)
        ToastService.error(extractApiErrorMessage(error, translate('chatbot.clearFailed')))
      }
    } finally {
      if (activeEpoch === sessionEpoch) {
        isClearing.value = false
      }
    }
  }

  function reset() {
    sessionEpoch += 1
    sendAbortController?.abort()
    sendAbortController = null
    clearAbortController?.abort()
    clearAbortController = null
    historyList.reset()
    isOpen.value = false
    isTyping.value = false
    isClearing.value = false
    hasLoadedHistory.value = false
    openedAt.value = 0
  }

  return {
    isOpen,
    messages,
    isLoadingHistory,
    isTyping,
    isClearing,
    hasLoadedHistory,
    openedAt,
    openChat,
    closeChat,
    toggleChat,
    fetchHistory,
    sendMessage,
    clearHistory,
    reset,
  }
})

export default useChatbotStore
