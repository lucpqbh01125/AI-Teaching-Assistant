<template>
  <div class="faq-section">
    <div class="faq-container">
      <h2 class="faq-title">{{ t('helpCenter.faq.title') }}</h2>
      <p class="faq-subtitle">{{ t('helpCenter.faq.subtitle') }}</p>

      <div class="faq-list">
        <div v-for="faq in faqs" :key="faq.id" class="faq-item">
          <button
            type="button"
            class="faq-question"
            :aria-expanded="faq.isOpen"
            @click="$emit('toggle', faq.id)"
          >
            <h3>{{ faq.question }}</h3>
            <div class="faq-icon" :class="{ active: faq.isOpen }">
              <VIcon :icon="APP_ICONS.CHEVRON_DOWN" size="1.25rem" :color="BASE_COLORS.slate500" />
            </div>
          </button>
          <div class="faq-answer" :class="{ active: faq.isOpen }">
            <p>{{ faq.answer }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { APP_ICONS, BASE_COLORS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

defineProps({
  faqs: { type: Array, default: () => [] },
})

defineEmits(['toggle'])

const { t } = useI18n()
</script>

<style scoped>
.faq-section {
  flex: 1;
  width: 100%;
  min-width: 0;
  padding: var(--card-pad, 1.7143rem);
  background-color: var(--color-surface);
  border-radius: var(--radius-lg, 1.1429rem);
  border: 0.0714rem solid var(--color-slate-200);
  box-shadow: var(--shadow-xs);
}

.faq-container {
  text-align: left;
  min-width: 0;
}

.faq-title {
  font-size: var(--fs-xl, 1.5rem);
  font-weight: 700;
  color: var(--color-slate-900);
  margin: 0 0 0.4286rem;
}

.faq-subtitle {
  font-size: 0.9643rem;
  color: var(--color-slate-500);
  margin: 0 0 1.4286rem;
  line-height: 1.5;
}

.faq-list {
  display: flex;
  flex-direction: column;
  gap: 0.7143rem;
}

.faq-item {
  background: var(--color-slate-50);
  border: 0.0714rem solid var(--color-slate-200);
  border-radius: var(--radius-md, 0.8571rem);
  overflow: hidden;
  transition:
    background-color 0.18s ease,
    border-color 0.18s ease,
    box-shadow 0.18s ease;
}

.faq-item:hover {
  background-color: var(--color-surface);
  border-color: var(--color-primary-200);
  box-shadow: var(--shadow-xs);
}

.faq-question {
  width: 100%;
  border: none;
  background: transparent;
  text-align: left;
  font-family: inherit;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.75rem;
  padding: 1rem 1.125rem;
  cursor: pointer;
  transition: background-color 0.18s ease;
}

.faq-question:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: -2px;
}

.faq-question h3 {
  font-size: 1rem;
  font-weight: 600;
  color: var(--color-slate-800);
  margin: 0;
  flex: 1;
  min-width: 0;
  line-height: 1.4;
}

.faq-icon {
  transition: transform 0.25s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.faq-icon.active {
  transform: rotate(180deg);
}

.faq-answer {
  max-height: 0;
  overflow: hidden;
  transition:
    max-height 0.3s ease,
    padding 0.3s ease;
  background-color: var(--color-surface);
}

.faq-answer.active {
  max-height: 36rem;
  padding: 0.2143rem 1.2143rem 1.1429rem;
}

.faq-answer p {
  font-size: 0.9643rem;
  color: var(--color-slate-600);
  line-height: 1.6;
  margin: 0;
}

@media (max-width: 22.4375rem) {
  .faq-question {
    padding: 0.8571rem 0.9286rem;
  }

  .faq-question h3 {
    font-size: 0.9286rem;
  }

  .faq-answer.active {
    padding: 0.1429rem 0.9286rem 0.9286rem;
  }

  .faq-answer p {
    font-size: 0.8929rem;
  }
}
</style>
