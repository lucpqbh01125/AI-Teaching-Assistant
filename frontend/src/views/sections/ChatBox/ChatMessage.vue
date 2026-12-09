<template>
  <div class="chat-message" :class="`chat-message--${message.type}`">
    <div v-if="message.type === 'ai'" class="chat-message__avatar">
      <VIcon :icon="APP_ICONS.ROBOT" size="1.05rem" :color="BASE_COLORS.white" />
    </div>
    <div class="chat-message__body">
      <div
        v-if="message.type === 'ai' && !message.isError"
        class="chat-message__content chat-message__markdown"
        v-html="renderedHtml"
      />
      <div v-else class="chat-message__content">
        {{ message.content }}
      </div>
      <div
        v-if="message.type === 'ai' && Array.isArray(message.sources) && message.sources.length"
        class="chat-message__sources"
      >
        <span v-for="src in message.sources" :key="src" class="chat-message__source-pill">
          <VIcon :icon="APP_ICONS.DOCUMENTS" size="0.75rem" />
          <span>{{ src }}</span>
        </span>
      </div>
    </div>
  </div>
</template>

<script>
import { Marked, Renderer } from 'marked'

function isSafeHttpUrl(rawHref) {
  if (typeof rawHref !== 'string') return false
  const trimmed = rawHref.trim()
  if (!/^https?:\/\//i.test(trimmed)) return false
  try {
    const parsed = new URL(trimmed)
    return parsed.protocol === 'http:' || parsed.protocol === 'https:'
  } catch {
    return false
  }
}

const safeRenderer = new Renderer()
safeRenderer.link = ({ href, title, text }) => {
  const safeText = text || ''
  if (!isSafeHttpUrl(href)) {
    return safeText
  }
  const safeHref = href.replace(/"/g, '&quot;')
  const titleAttr = title ? ` title="${String(title).replace(/"/g, '&quot;')}"` : ''
  return `<a href="${safeHref}"${titleAttr} target="_blank" rel="noopener noreferrer">${safeText}</a>`
}

const safeMarked = new Marked({
  breaks: true,
  gfm: true,
  renderer: safeRenderer,
})
</script>

<script setup>
import { computed } from 'vue'
import DOMPurify from 'dompurify'
import { APP_ICONS, BASE_COLORS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const props = defineProps({
  message: {
    type: Object,
    required: true,
    validator: (value) =>
      Boolean(value && value.id && value.type && typeof value.content === 'string'),
  },
})

function escapeRawHtml(text) {
  return String(text || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
}

function resolveSanitizer() {
  if (typeof DOMPurify?.sanitize === 'function') return DOMPurify
  if (typeof DOMPurify === 'function' && typeof window !== 'undefined') {
    return DOMPurify(window)
  }
  return null
}

const renderedHtml = computed(() => {
  if (props.message.type !== 'ai' || props.message.isError) return ''
  const safeInput = escapeRawHtml(props.message.content || '')
  const sanitizer = resolveSanitizer()
  if (!sanitizer || !sanitizer.isSupported) {
    return safeInput.replace(/\n/g, '<br>')
  }
  const rawHtml = safeMarked.parse(safeInput)
  return sanitizer.sanitize(rawHtml, {
    ALLOWED_URI_REGEXP: /^https?:\/\//i,
    ADD_ATTR: ['target', 'rel'],
  })
})
</script>

<style scoped>
.chat-message {
  display: flex;
  gap: 0.5rem;
  align-items: flex-start;
}

.chat-message--ai {
  justify-content: flex-start;
}

.chat-message--user {
  justify-content: flex-end;
}

.chat-message__avatar {
  width: 2rem;
  height: 2rem;
  border-radius: 50%;
  background: var(--gradient-brand);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.chat-message__body {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
  max-width: 18.5rem;
  min-width: 0;
}

.chat-message__content {
  padding: 0.625rem 0.875rem;
  border-radius: var(--radius-lg);
  font-size: 0.875rem;
  line-height: 1.55;
  overflow-wrap: anywhere;
}

.chat-message--ai .chat-message__content {
  background: var(--color-surface-subtle);
  color: var(--color-text);
  border: 1px solid var(--color-border-subtle);
  border-top-left-radius: 0.25rem;
}

.chat-message--user .chat-message__content {
  background: var(--color-primary-600);
  color: var(--color-white);
  border-top-right-radius: 0.25rem;
  font-weight: 500;
  white-space: pre-wrap;
}

.chat-message__markdown :deep(p) {
  margin: 0 0 0.4rem;
}

.chat-message__markdown :deep(p:last-child) {
  margin-bottom: 0;
}

.chat-message__markdown :deep(ul),
.chat-message__markdown :deep(ol) {
  margin: 0.25rem 0 0.4rem;
  padding-left: 1.25rem;
}

.chat-message__markdown :deep(h1),
.chat-message__markdown :deep(h2),
.chat-message__markdown :deep(h3) {
  font-size: 0.9375rem;
  margin: 0.25rem 0 0.35rem;
}

.chat-message__markdown :deep(code) {
  padding: 0.1rem 0.3rem;
  border-radius: 0.25rem;
  background: var(--color-surface-muted);
  font-size: 0.8125rem;
}

.chat-message__markdown :deep(blockquote) {
  margin: 0.35rem 0;
  padding-left: 0.625rem;
  border-left: 3px solid var(--color-primary-500);
  color: var(--color-text-secondary);
}

.chat-message__sources {
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem;
}

.chat-message__source-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  padding: 0.15rem 0.5rem;
  border-radius: var(--radius-pill);
  background: var(--color-primary-50);
  color: var(--color-primary-700);
  font-size: 0.72rem;
  font-weight: 600;
}
</style>
