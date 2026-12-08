<template>
  <div class="chat-message" :class="`chat-message--${message.type}`">
    <div v-if="message.type === 'ai'" class="chat-message__avatar">
      <VIcon :icon="APP_ICONS.ROBOT" size="1.2857rem" :color="BASE_COLORS.white" />
    </div>
    <div class="chat-message__content">
      {{ message.content }}
    </div>
  </div>
</template>

<script setup>
import { APP_ICONS, BASE_COLORS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

defineProps({
  message: {
    type: Object,
    required: true,
    validator: (value) =>
      Boolean(value && value.id && value.type && typeof value.content === 'string'),
  },
})
</script>

<style scoped>
.chat-message {
  display: flex;
  gap: 0.5714rem;
  align-items: flex-start;
}

.chat-message--ai {
  justify-content: flex-start;
}

.chat-message--user {
  justify-content: flex-end;
}

.chat-message__avatar {
  width: 2.1429rem;
  height: 2.1429rem;
  border-radius: 50%;
  background: var(--gradient-brand);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.chat-message__content {
  padding: 0.7143rem 1rem;
  border-radius: 1.1429rem;
  font-size: 1rem;
  line-height: 1.5;
  max-width: 19.2857rem;
  overflow-wrap: break-word;
  white-space: pre-wrap;
}

.chat-message--ai .chat-message__content {
  background: var(--color-slate-100);
  color: var(--color-slate-800);
  border-top-left-radius: 0.2857rem;
}

.chat-message--user .chat-message__content {
  background: var(--color-primary-600);
  color: var(--color-white);
  border-top-right-radius: 0.2857rem;
  font-weight: 500;
}
</style>
