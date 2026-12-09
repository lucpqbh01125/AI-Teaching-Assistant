import { parseToDate } from '@/utils/timezone'
import { CHAT_ROLE } from './constants/chatbot'

let localSeq = 0

export function createLocalMessage({ role = CHAT_ROLE.AI, content = '', createdAt = new Date() }) {
  localSeq += 1
  return {
    id: `local-${Date.now()}-${localSeq}`,
    role,
    type: role,
    content: String(content || ''),
    createdAt: parseToDate(createdAt) || new Date(),
  }
}

export function normalizeChatMessage(raw) {
  if (!raw || typeof raw !== 'object') return null
  const role =
    raw.role === CHAT_ROLE.AI || raw.type === CHAT_ROLE.AI ? CHAT_ROLE.AI : CHAT_ROLE.USER
  return {
    id: raw.id ?? `msg-${Date.now()}-${++localSeq}`,
    role,
    type: role,
    content: String(raw.content || ''),
    createdAt: parseToDate(raw.created_at) || new Date(),
  }
}
