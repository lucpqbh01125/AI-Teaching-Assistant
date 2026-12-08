<template>
  <div class="chatbot-root">
    <Transition name="slide-fade">
      <div v-if="isOpen" class="chat-box">
        <ChatBoxHeader @close="closeChat" @clear="handleClear" />
        <ChatMessages
          ref="messagesRef"
          :messages="messages"
          :is-typing="isTyping"
          :is-loading-history="isLoadingHistory"
          :time-open-chat="openedAt"
          :quick-prompts="quickPrompts"
          @select-prompt="handleSelectPrompt"
        />
        <ChatInput
          ref="inputRef"
          v-model="inputMessage"
          :is-typing="isTyping"
          @send="handleSend"
        />
      </div>
    </Transition>

    <button
      type="button"
      class="chatbot-fab"
      :class="{ 'chatbot-fab--open': isOpen }"
      :title="isOpen ? t('chatbot.closeAssistant') : t('chatbot.openAssistant')"
      @click="handleToggle"
    >
      <VIcon
        :icon="isOpen ? APP_ICONS.CLOSE : APP_ICONS.ROBOT"
        size="1.8571rem"
        :color="BASE_COLORS.white"
      />
    </button>
  </div>
</template>

<script setup>
import { nextTick, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { APP_ICONS, BASE_COLORS } from '@/constants'
import { useChatbot } from '@/modules/Chatbot'
import ConfirmService from '@/services/confirm.service'
import VIcon from '@/views/components/VIcon/VIcon.vue'

import ChatBoxHeader from './ChatBoxHeader.vue'
import ChatInput from './ChatInput.vue'
import ChatMessages from './ChatMessages.vue'

const { t } = useI18n()

const {
  isOpen,
  messages,
  isLoadingHistory,
  isTyping,
  openedAt,
  inputMessage,
  quickPrompts,
  openChat,
  closeChat,
  toggleChat,
  submitMessage,
  clearHistory,
} = useChatbot()

const messagesRef = ref(null)
const inputRef = ref(null)

watch(
  () => [messages.value.length, isTyping.value],
  async () => {
    if (isOpen.value) {
      await messagesRef.value?.scrollToBottom()
    }
  }
)

const handleToggle = async () => {
  await toggleChat()
  if (isOpen.value) {
    await nextTick()
    await messagesRef.value?.scrollToBottom()
    inputRef.value?.focus()
  }
}

const handleSend = async () => {
  await submitMessage()
  await messagesRef.value?.scrollToBottom()
}

const handleSelectPrompt = async (prompt) => {
  await submitMessage(prompt)
  await messagesRef.value?.scrollToBottom()
}

const handleClear = async () => {
  const confirmed = await ConfirmService.danger({
    title: t('chatbot.clearConfirmTitle'),
    message: t('chatbot.clearConfirmMessage'),
    confirmText: t('common.clear'),
    cancelText: t('common.cancel'),
  })
  if (confirmed) {
    await clearHistory()
  }
}

defineExpose({
  openChat,
  closeChat,
  isOpen,
})
</script>

<style scoped>
.chatbot-fab {
  position: fixed;
  right: 1.7143rem;
  bottom: 1.7143rem;
  width: 4rem;
  height: 4rem;
  border-radius: 50%;
  border: none;
  background: var(--gradient-brand);
  box-shadow: 0 0.5714rem 1.7143rem var(--color-primary-alpha-28);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  z-index: 9999;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.chatbot-fab:hover {
  transform: translateY(-0.1429rem) scale(1.04);
  box-shadow: 0 0.8571rem 2rem var(--color-primary-alpha-28);
}

.chat-box {
  position: fixed;
  bottom: 6.5714rem;
  right: 1.7143rem;
  width: 27.1429rem;
  max-width: calc(100vw - 2.2857rem);
  height: 35.7143rem;
  max-height: calc(100vh - 8.5714rem);
  background: var(--color-white);
  border: 0.0714rem solid var(--color-slate-200);
  border-radius: var(--radius-lg, 1.1429rem);
  box-shadow:
    0 0.8571rem 2rem var(--color-ink-alpha-12),
    0 1.7143rem 3.4286rem var(--color-ink-alpha-08);
  display: flex;
  flex-direction: column;
  z-index: 9998;
  overflow: hidden;
}

.slide-fade-enter-active,
.slide-fade-leave-active {
  transition: all 0.25s ease;
}

.slide-fade-enter-from,
.slide-fade-leave-to {
  transform: translateY(1.1429rem);
  opacity: 0;
}

@media (max-width: 48rem) {
  .chatbot-fab {
    right: 1rem;
    bottom: calc(var(--bottom-nav-h, 4.2857rem) + 0.8571rem + var(--safe-bottom, 0rem));
    width: 3.5714rem;
    height: 3.5714rem;
  }

  .chat-box {
    right: 0.7143rem;
    left: 0.7143rem;
    width: auto;
    bottom: calc(var(--bottom-nav-h, 4.2857rem) + 5rem + var(--safe-bottom, 0rem));
    height: min(31.4286rem, calc(100dvh - var(--header-h, 4rem) - var(--bottom-nav-h, 4.2857rem) - 6.5rem));
  }
}

@media (max-width: 22.4375rem) {
  .chatbot-fab {
    width: 3.2143rem;
    height: 3.2143rem;
    right: 0.7143rem;
  }
}
</style>
