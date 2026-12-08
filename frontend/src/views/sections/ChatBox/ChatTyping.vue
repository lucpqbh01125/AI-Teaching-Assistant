<template>
  <div class="chat-typing">
    <div class="chat-typing__avatar">
      <VIcon :icon="APP_ICONS.ROBOT" size="1.2857rem" :color="BASE_COLORS.white" />
    </div>
    <div class="chat-typing__indicator">
      <span class="chat-typing__dot" />
      <span class="chat-typing__dot" />
      <span class="chat-typing__dot" />
    </div>
  </div>
</template>

<script setup>
import { APP_ICONS, BASE_COLORS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'
</script>

<style scoped>
.chat-typing {
  display: flex;
  gap: 0.5714rem;
  align-items: flex-start;
}

.chat-typing__avatar {
  width: 2.1429rem;
  height: 2.1429rem;
  border-radius: 50%;
  background: var(--gradient-brand);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.chat-typing__indicator {
  background: var(--color-slate-100);
  padding: 0.8571rem 1.1429rem;
  border-radius: 1.1429rem;
  border-top-left-radius: 0.2857rem;
  display: flex;
  gap: 0.3571rem;
  align-items: center;
  min-height: 1.7143rem;
}

.chat-typing__dot {
  width: 0.5rem;
  height: 0.5rem;
  border-radius: 50%;
  background: var(--color-slate-400);
  animation: chat-typing-bounce 1.4s infinite;
}

.chat-typing__dot:nth-child(2) {
  animation-delay: 0.2s;
}

.chat-typing__dot:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes chat-typing-bounce {
  0%,
  60%,
  100% {
    opacity: 0.5;
    transform: translateY(0);
  }
  30% {
    opacity: 1;
    transform: translateY(-0.4286rem);
  }
}
</style>
