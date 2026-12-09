<template>
  <div class="chat-box-header">
    <div class="chat-box-header__brand">
      <div class="chat-box-header__avatar">
        <VIcon :icon="APP_ICONS.ROBOT" size="1.4286rem" :color="BASE_COLORS.white" />
      </div>
      <div>
        <h2 class="chat-box-header__title">{{ displayTitle }}</h2>
        <span class="chat-box-header__status">{{ t('chatbot.statusOnline') }}</span>
      </div>
    </div>

    <div class="chat-box-header__actions">
      <button
        type="button"
        class="chat-box-header__icon-btn"
        :title="t('chatbot.clearConversation')"
        :aria-label="t('chatbot.clearConversation')"
        @click="$emit('clear')"
      >
        <VIcon :icon="APP_ICONS.CHAT_CLEAR" size="1.2857rem" />
      </button>
      <button
        type="button"
        class="chat-box-header__icon-btn"
        :title="t('common.close')"
        :aria-label="t('common.close')"
        @click="$emit('close')"
      >
        <VIcon :icon="APP_ICONS.CLOSE" size="1.4286rem" />
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { APP_ICONS, BASE_COLORS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const props = defineProps({
  title: {
    type: String,
    default: '',
  },
})

defineEmits(['close', 'clear'])

const { t } = useI18n()
const displayTitle = computed(() => props.title || t('chatbot.title'))
</script>

<style scoped>
.chat-box-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 1.1429rem;
  border-bottom: 0.0714rem solid var(--color-slate-200);
  background: var(--color-surface);
}

.chat-box-header__brand {
  display: flex;
  align-items: center;
  gap: 0.7143rem;
}

.chat-box-header__avatar {
  width: 2.4286rem;
  height: 2.4286rem;
  border-radius: 50%;
  background: var(--gradient-brand);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.chat-box-header__title {
  font-size: 1.0714rem;
  line-height: 1.4286rem;
  font-weight: 600;
  color: var(--color-slate-900);
  margin: 0;
}

.chat-box-header__status {
  font-size: 0.7857rem;
  color: var(--color-success-700);
  font-weight: 500;
}

.chat-box-header__actions {
  display: flex;
  align-items: center;
  gap: 0.2857rem;
}

.chat-box-header__icon-btn {
  background: transparent;
  border: none;
  cursor: pointer;
  color: var(--color-slate-500);
  width: 2.2857rem;
  height: 2.2857rem;
  border-radius: var(--radius-sm, 0.5714rem);
  display: flex;
  align-items: center;
  justify-content: center;
  transition:
    background-color 0.15s ease,
    color 0.15s ease;
}

.chat-box-header__icon-btn:hover {
  background-color: var(--color-slate-100);
  color: var(--color-slate-900);
}
</style>
