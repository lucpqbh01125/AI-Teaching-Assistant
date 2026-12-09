<template>
  <div class="main-content">
    <div class="help-center-container">
      <section class="help-hero">
        <div class="help-hero__decor" aria-hidden="true">
          <svg viewBox="0 0 600 220" fill="none" preserveAspectRatio="none" class="help-hero__svg">
            <circle cx="520" cy="40" r="95" fill="currentColor" opacity="0.1" />
            <circle cx="70" cy="195" r="80" fill="currentColor" opacity="0.08" />
            <rect
              x="460"
              y="130"
              width="44"
              height="44"
              rx="12"
              fill="currentColor"
              opacity="0.09"
            />
          </svg>
        </div>

        <div class="help-hero__inner">
          <span class="help-hero__badge">
            <VIcon :icon="APP_ICONS.HELP" size="1rem" />
            <span>{{ t('routes.helpCenter') }}</span>
          </span>

          <h1 class="help-title">{{ t('helpCenter.title') }}</h1>
          <i18n-t keypath="helpCenter.subtitle" tag="p" class="help-subtitle">
            <template #link>
              <span class="support-link">{{ t('helpCenter.subtitleLink') }}</span>
            </template>
          </i18n-t>

          <div class="search-section">
            <div class="search-container">
              <VInput
                v-model="searchQuery"
                type="search"
                size="lg"
                :icon="APP_ICONS.SEARCH"
                :placeholder="t('helpCenter.searchPlaceholder')"
                :clear-label="t('common.clear')"
                clearable
              />
            </div>
          </div>

          <div class="popular-topics">
            <span class="topics-label">{{ t('helpCenter.popularTopicsLabel') }}</span>
            <div class="topic-tags">
              <button
                v-for="topic in popularTopics"
                :key="topic"
                type="button"
                class="topic-tag"
                :class="{ 'is-active': searchQuery === topic }"
                @click="searchQuery = searchQuery === topic ? '' : topic"
              >
                {{ topic }}
              </button>
            </div>
          </div>
        </div>
      </section>

      <div class="help-cards-section">
        <VNoData
          v-if="filteredHelpCards.length === 0"
          variant="search"
          compact
          :action-label="t('common.clear')"
          :action-icon="APP_ICONS.CLOSE"
          @action="searchQuery = ''"
        />
        <div v-else class="help-cards-grid r-grid-3">
          <article v-for="card in filteredHelpCards" :key="card.id" class="help-card">
            <div class="card-icon" :class="`card-icon--${card.tone}`">
              <VIcon :icon="card.icon" size="1.7857rem" />
            </div>
            <h3 class="card-title">{{ card.title }}</h3>
            <p class="card-description">{{ card.description }}</p>
            <a href="#faq" class="card-link">{{ t('helpCenter.learnMore') }}</a>
          </article>
        </div>
      </div>
    </div>

    <div id="faq" class="faq-contact-section">
      <HelpFaqSection :faqs="filteredFaqs" @toggle="toggleFaq" />
      <HelpContactSection
        v-model:form="contactForm"
        :submitting="submitting"
        @submit="submitContactForm"
      />
    </div>
  </div>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { APP_ICONS } from '@/constants'
import { useHelpCenter } from '@/modules/HelpCenter'
import VIcon from '@/views/components/VIcon/VIcon.vue'
import VInput from '@/views/components/VInput/VInput.vue'
import VNoData from '@/views/components/VNoData/VNoData.vue'
import HelpContactSection from '@/views/sections/HelpCenter/HelpContactSection.vue'
import HelpFaqSection from '@/views/sections/HelpCenter/HelpFaqSection.vue'

const { t } = useI18n()

const {
  searchQuery,
  popularTopics,
  filteredHelpCards,
  filteredFaqs,
  contactForm,
  submitting,
  toggleFaq,
  submitContactForm,
} = useHelpCenter()
</script>

<style scoped>
.main-content {
  flex: 1;
  padding: var(--page-pad-y, 1.5rem) var(--page-pad-x, 2rem);
  overflow-y: auto;
  overflow-x: hidden;
  background-color: var(--color-bg);
}

.help-center-container {
  max-width: 75rem;
  margin: 0 auto;
}

.help-hero {
  position: relative;
  overflow: hidden;
  border-radius: var(--radius-xl, 1.4286rem);
  padding: 2.2857rem 1.7143rem;
  background: var(--gradient-brand);
  color: var(--color-white);
  box-shadow: var(--shadow-md);
  text-align: center;
}

.help-hero__decor {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.help-hero__svg {
  width: 100%;
  height: 100%;
}

.help-hero__inner {
  position: relative;
  z-index: 1;
  max-width: 46rem;
  margin: 0 auto;
}

.help-hero__badge {
  display: inline-flex;
  align-items: center;
  gap: 0.3571rem;
  padding: 0.2143rem 0.7857rem;
  border-radius: var(--radius-pill, 71.3571rem);
  background: var(--color-surface-alpha-16);
  border: 0.0714rem solid var(--color-surface-alpha-24);
  font-size: 0.8214rem;
  font-weight: 600;
  margin-bottom: 0.8571rem;
}

.help-title {
  font-size: var(--fs-2xl, 2.1429rem);
  font-weight: 700;
  color: var(--color-white);
  margin: 0 0 0.7143rem;
  letter-spacing: -0.02em;
  line-height: 1.2;
}

.help-subtitle {
  font-size: var(--fs-base, 1rem);
  color: var(--color-surface-alpha-92);
  line-height: 1.55;
  margin: 0 0 1.5rem;
}

.support-link {
  color: var(--color-white);
  font-weight: 700;
  text-decoration: underline;
}

.search-section {
  margin-bottom: 1.1429rem;
}

.search-container {
  position: relative;
  max-width: 38rem;
  margin: 0 auto;
}

.search-container :deep(.ui-input__control) {
  border-color: var(--color-surface-alpha-24);
  box-shadow: var(--shadow-md);
}

.search-container :deep(.ui-input__control:focus) {
  border-color: var(--color-white);
  box-shadow: 0 0 0 0.2143rem var(--color-surface-alpha-24);
}

.popular-topics {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.7143rem;
  flex-wrap: wrap;
}

.topics-label {
  font-size: 0.8571rem;
  color: var(--color-surface-alpha-85);
  font-weight: 500;
}

.topic-tags {
  display: flex;
  justify-content: center;
  gap: 0.4286rem;
  flex-wrap: wrap;
}

.topic-tag {
  padding: 0.3571rem 0.8571rem;
  background-color: var(--color-surface-alpha-16);
  color: var(--color-white);
  border: 0.0714rem solid var(--color-surface-alpha-24);
  border-radius: var(--radius-pill, 71.3571rem);
  font-size: 0.8571rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.18s ease;
}

.topic-tag:hover,
.topic-tag.is-active {
  background-color: var(--color-surface);
  color: var(--color-primary-600);
}

.help-cards-section {
  margin-top: var(--section-gap, 1.75rem);
  width: 100%;
}

.help-card {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  padding: var(--card-pad, 1.4286rem);
  text-align: left;
  border-radius: var(--radius-lg, 1.1429rem);
  transition:
    transform 0.22s ease,
    box-shadow 0.22s ease,
    border-color 0.22s ease;
  border: 0.0714rem solid var(--color-slate-200);
  background: var(--color-surface);
  box-shadow: var(--shadow-xs);
  height: 100%;
}

.help-card:hover {
  border-color: var(--color-primary-200);
  transform: translateY(-0.2143rem);
  box-shadow: var(--shadow-md);
}

.card-icon {
  margin-bottom: 1rem;
  display: flex;
  justify-content: center;
  align-items: center;
  width: 3.2143rem;
  height: 3.2143rem;
  border-radius: var(--radius-md, 0.8571rem);
}

.card-icon--blue {
  background: var(--color-primary-50);
  color: var(--color-primary-600);
}

.card-icon--indigo {
  background: var(--color-accent-50);
  color: var(--color-accent-600);
}

.card-icon--emerald {
  background: var(--color-success-50);
  color: var(--color-success-700);
}

.card-icon--amber {
  background: var(--color-warning-50);
  color: var(--color-warning-700);
}

.card-icon--purple {
  background: var(--color-accent-50);
  color: var(--color-accent-600);
}

.card-icon--rose {
  background: var(--color-danger-50);
  color: var(--color-danger-600);
}

.card-title {
  font-size: 1.1429rem;
  font-weight: 700;
  margin: 0 0 0.5rem;
  color: var(--color-slate-900);
}

.card-description {
  font-size: 0.9286rem;
  color: var(--color-slate-600);
  line-height: 1.55;
  margin: 0 0 1.1429rem;
  flex: 1;
}

.card-link {
  font-size: 0.9286rem;
  font-weight: 600;
  color: var(--color-primary-600);
  text-decoration: none;
  margin-top: auto;
}

.card-link:hover {
  text-decoration: underline;
}

.faq-contact-section {
  max-width: 75rem;
  margin: var(--section-gap, 2rem) auto 0;
  display: flex;
  gap: var(--section-gap, 2rem);
  align-items: flex-start;
}

@media (max-width: 64rem) {
  .faq-contact-section {
    flex-direction: column;
    gap: 1.4286rem;
  }
}

@media (max-width: 48rem) {
  .help-hero {
    padding: 1.5714rem 1.1429rem;
    border-radius: var(--radius-lg, 1.0714rem);
  }
}

@media (max-width: 22.4375rem) {
  .help-hero {
    padding: 1.2857rem 0.8571rem;
  }
}
</style>
