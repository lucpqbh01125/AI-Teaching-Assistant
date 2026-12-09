<template>
  <div
    class="upload-dropzone"
    :class="{ 'is-dragging': isDragging, 'is-processing': processing }"
    role="button"
    tabindex="0"
    @click="onBrowse"
    @keydown.enter.prevent="onBrowse"
    @keydown.space.prevent="onBrowse"
    @dragenter.prevent="onDragEnter"
    @dragover.prevent="onDragOver"
    @dragleave.prevent="onDragLeave"
    @drop.prevent="onDrop"
  >
    <div class="upload-dropzone__icon">
      <VIcon :icon="APP_ICONS.CLOUD_UPLOAD" size="1.7143rem" />
    </div>

    <div class="upload-dropzone__text">
      <div class="upload-dropzone__title">{{ t('documents.uploadDropTitle') }}</div>
      <div class="upload-dropzone__hint">{{ t('documents.uploadDropHint') }}</div>
    </div>

    <div class="upload-dropzone__formats" aria-hidden="true">
      <span class="format-badge format-badge--pdf">PDF</span>
      <span class="format-badge format-badge--docx">DOCX</span>
      <span class="format-badge format-badge--pptx">PPTX</span>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { APP_ICONS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const props = defineProps({
  processing: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['browse', 'upload-file'])

const { t } = useI18n()
const isDragging = ref(false)
let dragDepth = 0

const onBrowse = () => {
  if (props.processing) return
  emit('browse')
}

const onDragEnter = () => {
  if (props.processing) return
  dragDepth += 1
  isDragging.value = true
}

const onDragOver = () => {
  if (props.processing) return
  isDragging.value = true
}

const onDragLeave = () => {
  dragDepth = Math.max(0, dragDepth - 1)
  if (dragDepth === 0) {
    isDragging.value = false
  }
}

const onDrop = (event) => {
  dragDepth = 0
  isDragging.value = false
  if (props.processing) return
  const file = event?.dataTransfer?.files?.[0]
  if (file) {
    emit('upload-file', file)
  }
}
</script>

<style scoped>
.upload-dropzone {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 1.0714rem 1.2857rem;
  margin-bottom: var(--section-gap, 1.5rem);
  border-radius: var(--radius-lg, 1.1429rem);
  border: 0.1429rem dashed var(--color-primary-200);
  background: linear-gradient(135deg, var(--color-primary-50) 0%, var(--color-surface) 100%);
  cursor: pointer;
  transition:
    border-color 0.2s ease,
    background-color 0.2s ease,
    transform 0.2s ease,
    box-shadow 0.2s ease;
}

.upload-dropzone:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
}

.upload-dropzone:hover,
.upload-dropzone.is-dragging {
  border-color: var(--color-primary-500);
  background: var(--color-primary-50);
  box-shadow: var(--shadow-sm);
  transform: translateY(-0.0714rem);
}

.upload-dropzone.is-processing {
  opacity: 0.7;
  pointer-events: none;
}

.upload-dropzone__icon {
  width: 3rem;
  height: 3rem;
  border-radius: var(--radius-md, 0.8571rem);
  background: var(--color-surface);
  color: var(--color-primary-600);
  border: 0.0714rem solid var(--color-primary-100);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: var(--shadow-xs);
}

.upload-dropzone__text {
  flex: 1;
  min-width: 0;
}

.upload-dropzone__title {
  font-size: 0.9643rem;
  font-weight: 700;
  color: var(--color-slate-800);
  line-height: 1.3;
}

.upload-dropzone__hint {
  font-size: 0.8571rem;
  color: var(--color-slate-500);
  margin-top: 0.1429rem;
}

.upload-dropzone__formats {
  display: flex;
  align-items: center;
  gap: 0.3571rem;
  flex-shrink: 0;
}

.format-badge {
  padding: 0.2143rem 0.5rem;
  border-radius: var(--radius-sm, 0.4286rem);
  font-size: 0.7143rem;
  font-weight: 700;
  letter-spacing: 0.03em;
}

.format-badge--pdf {
  background: var(--color-danger-50);
  color: var(--color-danger-600);
}

.format-badge--docx {
  background: var(--color-primary-50);
  color: var(--color-primary-600);
}

.format-badge--pptx {
  background: var(--color-warning-50);
  color: var(--color-warning-700);
}

@media (max-width: 47.9375rem) {
  .upload-dropzone {
    flex-direction: column;
    text-align: center;
    padding: 1rem;
    gap: 0.7143rem;
  }
}

@media (max-width: 22.4375rem) {
  .upload-dropzone {
    padding: 0.8571rem 0.7143rem;
  }

  .upload-dropzone__title {
    font-size: 0.8929rem;
  }
}
</style>
