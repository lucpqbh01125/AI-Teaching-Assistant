import { FILE_EXTENSION_LABELS } from '@/constants'

/**
 * Resolve a display file type label (PDF, DOCX, PPTX, FOLDER, ...) from filename or MIME type.
 */
export function getFileType(input, itemType = null) {
  if (itemType === 'folder') return 'FOLDER'
  if (!input || typeof input !== 'string') return 'FILE'

  const lower = input.toLowerCase().trim()

  if (lower.includes('/')) {
    if (lower.includes('pdf')) return 'PDF'
    if (lower.includes('word') || lower.includes('document')) return 'DOCX'
    if (lower.includes('presentation') || lower.includes('powerpoint')) return 'PPTX'
    if (lower.includes('sheet') || lower.includes('excel')) return 'XLSX'
    if (lower.startsWith('image/')) return 'IMAGE'
    if (lower.startsWith('text/')) return 'TXT'
  }

  const parts = lower.split('.')
  if (parts.length > 1) {
    const ext = parts.pop()
    if (ext && FILE_EXTENSION_LABELS[ext]) {
      return FILE_EXTENSION_LABELS[ext]
    }
    if (ext) return ext.toUpperCase()
  }

  return 'FILE'
}

/**
 * Format byte count into a human-readable string.
 * Distinguishes missing/invalid values ('—') from valid zero ('0 B').
 */
export function formatFileSize(bytes) {
  if (
    bytes === null ||
    bytes === undefined ||
    typeof bytes === 'boolean' ||
    typeof bytes === 'object'
  ) {
    return '—'
  }
  if (typeof bytes === 'string' && bytes.trim() === '') {
    return '—'
  }

  const numeric = Number(bytes)
  if (!Number.isFinite(numeric) || numeric < 0) {
    return '—'
  }

  const normalized = Object.is(numeric, -0) ? 0 : numeric
  if (normalized === 0) return '0 B'

  const units = ['B', 'KB', 'MB', 'GB', 'TB']
  let size = normalized
  let unitIndex = 0
  while (size >= 1024 && unitIndex < units.length - 1) {
    size /= 1024
    unitIndex += 1
  }
  return unitIndex === 0 ? `${Math.round(size)} B` : `${size.toFixed(1)} ${units[unitIndex]}`
}

/**
 * Truncate a long file name (code-point safe for emoji/surrogate pairs) while preserving extension.
 */
export function truncateFileName(name, maxLength = 25) {
  if (!name || typeof name !== 'string') return ''
  const chars = Array.from(name)
  if (chars.length <= maxLength) return name

  const lastDot = name.lastIndexOf('.')
  if (lastDot <= 0 || lastDot === name.length - 1) {
    return `${chars.slice(0, Math.max(1, maxLength - 3)).join('')}...`
  }

  const ext = name.slice(lastDot)
  const extChars = Array.from(ext)
  const baseLength = Math.max(1, maxLength - extChars.length - 3)
  return `${chars.slice(0, baseLength).join('')}...${ext}`
}
