<template>
  <div ref="scrollRef" class="chat-messages">
    <div class="chat-messages__container">
      <div v-if="displayTime" class="chat-messages__time">
        {{ displayTime }}
      </div>

      <VLoadingState v-if="isLoadingHistory" icon-size="1.5714rem" />

      <ChatMessage v-for="message in messages" :key="message.id" :message="message" />

      <div v-if="showQuickPrompts" class="chat-messages__prompts">
        <button
          v-for="prompt in quickPrompts"
          :key="prompt"
          type="button"
          class="chat-messages__prompt-chip"
          @click="$emit('select-prompt', prompt)"
        >
          {{ prompt }}
        </button>
      </div>

      <ChatTyping v-if="isTyping" />
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, ref } from 'vue'
import { useLocale } from '@/composables/useLocale'
import VLoadingState from '@/views/components/VLoadingState/VLoadingState.vue'
import ChatMessage from './ChatMessage.vue'
import ChatTyping from './ChatTyping.vue'

const props = defineProps({
  messages: {
    type: Array,
    default: () => [],
  },
  isTyping: {
    type: Boolean,
    default: false,
  },
  isLoadingHistory: {
    type: Boolean,
    default: false,
  },
  timeOpenChat: {
    type: Number,
    default: 0,
  },
  quickPrompts: {
    type: Array,
    default: () => [],
  },
})

defineEmits(['select-prompt'])

const { intlLocale } = useLocale()
const scrollRef = ref(null)

const displayTime = computed(() => {
  if (!props.timeOpenChat) return ''
  const date = new Date(props.timeOpenChat)
  if (Number.isNaN(date.getTime())) return ''
  return date.toLocaleString(intlLocale.value, {
    weekday: 'short',
    hour: '2-digit',
    minute: '2-digit',
  })
})

const showQuickPrompts = computed(
  () =>
    !props.isLoadingHistory &&
    !props.isTyping &&
    props.messages.length <= 1 &&
    props.quickPrompts.length > 0,
)

const scrollToBottom = async () => {
  await nextTick()
  const el = scrollRef.value
  if (!el) return
  el.scrollTo({
    top: el.scrollHeight,
    behavior: 'smooth',
  })
}

defineExpose({
  scrollToBottom,
})
</script>

<style scoped>
.chat-messages {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  background: var(--color-surface);
}

.chat-messages__container {
  padding: 1.1429rem;
  display: flex;
  flex-direction: column;
  gap: 0.8571rem;
}

.chat-messages__time {
  font-size: 0.8571rem;
  line-height: 1.1429rem;
  color: var(--color-slate-400);
  text-align: center;
}

.chat-messages__prompts {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5714rem;
  margin-top: 0.2857rem;
}

.chat-messages__prompt-chip {
  background: var(--color-primary-50);
  color: var(--color-primary-600);
  border: 0.0714rem solid var(--color-primary-200);
  border-radius: 71.3571rem;
  padding: 0.4286rem 0.8571rem;
  font-size: 0.8571rem;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.15s ease;
}

.chat-messages__prompt-chip:hover {
  background: var(--color-primary-100);
}
</style>
