<template>
  <nav
    v-if="resolvedItems.length > 0"
    class="v-breadcrumb"
    :class="`v-breadcrumb--${size}`"
    :aria-label="t('common.breadcrumb')"
  >
    <ol class="v-breadcrumb__list">
      <li
        v-for="(item, index) in resolvedItems"
        :key="`${item.label}-${index}`"
        class="v-breadcrumb__item"
      >
        <VIcon
          v-if="index > 0"
          :icon="APP_ICONS.CHEVRON_RIGHT"
          size="1.1429rem"
          class="v-breadcrumb__sep"
        />

        <span
          v-if="isCurrent(index)"
          class="v-breadcrumb__current"
          aria-current="page"
        >
          <VIcon v-if="item.icon" :icon="item.icon" size="1.0714rem" />
          <span class="v-breadcrumb__label">{{ item.label }}</span>
        </span>

        <button
          v-else-if="typeof item.onClick === 'function'"
          type="button"
          class="v-breadcrumb__link"
          @click="handleClick(item)"
        >
          <VIcon v-if="item.icon" :icon="item.icon" size="1.0714rem" />
          <span class="v-breadcrumb__label">{{ item.label }}</span>
        </button>

        <router-link
          v-else-if="item.to"
          :to="item.to"
          class="v-breadcrumb__link"
          @click="$emit('select', item)"
        >
          <VIcon v-if="item.icon" :icon="item.icon" size="1.0714rem" />
          <span class="v-breadcrumb__label">{{ item.label }}</span>
        </router-link>

        <span v-else class="v-breadcrumb__text">
          <VIcon v-if="item.icon" :icon="item.icon" size="1.0714rem" />
          <span class="v-breadcrumb__label">{{ item.label }}</span>
        </span>
      </li>
    </ol>
  </nav>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useBreadcrumb } from '@/composables/useBreadcrumb'
import { APP_ICONS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const props = defineProps({
  items: {
    type: Array,
    default: null,
  },
  size: {
    type: String,
    default: 'md',
    validator: (v) => ['md', 'lg'].includes(v),
  },
})

const emit = defineEmits(['select'])

const { t } = useI18n()
const { breadcrumbs } = useBreadcrumb()

const resolvedItems = computed(() =>
  Array.isArray(props.items) ? props.items : breadcrumbs.value
)

const isCurrent = (index) => index === resolvedItems.value.length - 1

const handleClick = (item) => {
  item.onClick?.(item)
  emit('select', item)
}
</script>

<style scoped>
.v-breadcrumb {
  width: 100%;
  overflow-x: auto;
  scrollbar-width: none;
  -webkit-overflow-scrolling: touch;
}

.v-breadcrumb::-webkit-scrollbar {
  display: none;
}

.v-breadcrumb__list {
  display: inline-flex;
  align-items: center;
  gap: 0.2143rem;
  list-style: none;
  margin: 0;
  padding: 0;
  white-space: nowrap;
}

.v-breadcrumb__item {
  display: inline-flex;
  align-items: center;
  gap: 0.2143rem;
  min-width: 0;
}

.v-breadcrumb__sep {
  color: var(--color-slate-400);
  flex-shrink: 0;
}

.v-breadcrumb__link,
.v-breadcrumb__current,
.v-breadcrumb__text {
  display: inline-flex;
  align-items: center;
  gap: 0.3571rem;
  padding: 0.2857rem 0.5714rem;
  border-radius: var(--radius-sm, 0.5rem);
  font-size: 0.8929rem;
  line-height: 1.25;
  text-decoration: none;
  border: none;
  background: transparent;
  font-family: inherit;
}

.v-breadcrumb__link {
  color: var(--color-slate-600);
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.16s ease, color 0.16s ease;
}

.v-breadcrumb__link:hover {
  background: var(--color-primary-50);
  color: var(--color-primary-600);
}

.v-breadcrumb__current {
  color: var(--color-primary-600);
  background: var(--color-primary-50);
  font-weight: 700;
}

.v-breadcrumb__text {
  color: var(--color-slate-500);
  font-weight: 500;
}

.v-breadcrumb--lg .v-breadcrumb__link,
.v-breadcrumb--lg .v-breadcrumb__current,
.v-breadcrumb--lg .v-breadcrumb__text {
  font-size: 1.0357rem;
  padding: 0.3571rem 0.6429rem;
}

.v-breadcrumb__label {
  max-width: 16rem;
  overflow: hidden;
  text-overflow: ellipsis;
}

@media (max-width: 22.4375rem) {
  .v-breadcrumb__link,
  .v-breadcrumb__current,
  .v-breadcrumb__text,
  .v-breadcrumb--lg .v-breadcrumb__link,
  .v-breadcrumb--lg .v-breadcrumb__current,
  .v-breadcrumb--lg .v-breadcrumb__text {
    padding: 0.2143rem 0.4286rem;
    font-size: 0.8214rem;
  }

  .v-breadcrumb__label {
    max-width: 9rem;
  }
}
</style>
