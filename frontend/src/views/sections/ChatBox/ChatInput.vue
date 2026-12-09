<template>
  <div class="chat-input">
    <VInput
      ref="inputRef"
      v-model="inputValue"
      type="text"
      size="md"
      :placeholder="t('chatbot.inputPlaceholder')"
      :disabled="isTyping"
      @enter="handleSend"
    />

    <VButton
      variant="primary"
      size="md"
      icon-only
      rounded
      :icon="APP_ICONS.SEND"
      :disabled="isDisabled"
      :title="t('chatbot.sendMessage')"
      :aria-label="t('chatbot.sendMessage')"
      @click="handleSend"
    />
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { APP_ICONS } from '@/constants'
import VButton from '@/views/components/VButton/VButton.vue'
import VInput from '@/views/components/VInput/VInput.vue'

const props = defineProps({
  modelValue: {
    type: String,
    default: '',
  },
  isTyping: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:modelValue', 'send'])
const { t } = useI18n()
const inputRef = ref(null)

const inputValue = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value),
})

const isDisabled = computed(() => props.isTyping || !inputValue.value.trim())

const handleSend = () => {
  if (isDisabled.value) return
  emit('send')
}

defineExpose({
  focus: () => inputRef.value?.focus(),
})
</script>

<style scoped>
.chat-input {
  display: flex;
  gap: 0.5714rem;
  padding: 0.7857rem 0.9286rem;
  border-top: 0.0714rem solid var(--color-slate-200);
  background: var(--color-surface);
  align-items: center;
}
</style>
