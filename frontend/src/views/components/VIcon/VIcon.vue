<template>
  <span
    class="ui-icon material-symbols-outlined"
    :class="{
      'ui-icon--spin': spin,
      'material-symbols-outlined--filled': filled,
    }"
    :style="iconStyle"
    :title="title || undefined"
    aria-hidden="true"
  >
    {{ icon }}
  </span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  icon: {
    type: String,
    required: true,
  },
  size: {
    type: String,
    default: '1.4286rem',
  },
  color: {
    type: String,
    default: 'currentColor',
  },
  spin: {
    type: Boolean,
    default: false,
  },
  filled: {
    type: Boolean,
    default: false,
  },
  title: {
    type: String,
    default: '',
  },
})

const iconStyle = computed(() => ({
  fontSize: props.size,
  color: props.color,
  width: props.size,
  height: props.size,
}))
</script>

<style scoped>
.ui-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  line-height: 1;
  user-select: none;
}

.ui-icon--spin {
  animation: ui-icon-spin 1s linear infinite;
}

@keyframes ui-icon-spin {
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
}
</style>
