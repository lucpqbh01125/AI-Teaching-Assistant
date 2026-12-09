import { mount } from '@vue/test-utils'
import axios from 'axios'
import { createPinia, setActivePinia } from 'pinia'
import { ref } from 'vue'
import { createI18n } from 'vue-i18n'
import { describe, expect, it, vi, beforeEach } from 'vitest'
import { AccountApi, ProfileApi } from '@/api'
import { useDirtyGuard } from '@/composables/useDirtyGuard'
import { useEventColors } from '@/composables/useEventColors'
import { PAGINATION, normalizeEventTypeOption } from '@/constants'
import { applyDefaultInterceptors } from '@/http/interceptors/default'
import enLocale from '@/locales/en'
import viLocale from '@/locales/vi'
import { generateDocumentsChartData } from '@/modules/Chart/chartData'
import { mapDocumentItem, mapFolderItem } from '@/modules/Documents/documentMapper'
import {
  parseContentDispositionFilename,
  validateClientUploadFile,
} from '@/modules/Documents/useDocumentActions'
import { isNotificationUnread, normalizeNotification } from '@/modules/Notification/normalizer'
import { renderTemplateContent } from '@/modules/Templates'
import ConfirmService from '@/services/confirm.service'
import ToastService from '@/services/toast.service'
import { useAuthStore } from '@/stores/modules/auth'
import { formatTimeAgo } from '@/utils/date'
import { formatFileSize, truncateFileName } from '@/utils/file'
import { handleCommonError } from '@/utils/handleCommonError'
import { buildListParams, normalizeListResponse, parseStrictNonNegativeNumber } from '@/utils/list'
import { parseToDate, toBackendDatetime } from '@/utils/timezone'
import VInput from '@/views/components/VInput/VInput.vue'
import VSelect from '@/views/components/VSelect/VSelect.vue'
import VTextarea from '@/views/components/VTextarea/VTextarea.vue'
import ChatMessage from '@/views/sections/ChatBox/ChatMessage.vue'

function flattenKeys(obj, prefix = '') {
  return Object.entries(obj).flatMap(([key, val]) => {
    const path = prefix ? `${prefix}.${key}` : key
    if (val && typeof val === 'object' && !Array.isArray(val)) {
      return flattenKeys(val, path)
    }
    return [path]
  })
}

describe('Rule 1.1 & 1.4: Formatting utilities (missing vs zero, referenceTime, UTC ISO)', () => {
  it('formatFileSize returns em-dash for missing/invalid inputs and 0 B only for valid zero', () => {
    expect(formatFileSize(null)).toBe('—')
    expect(formatFileSize(undefined)).toBe('—')
    expect(formatFileSize('')).toBe('—')
    expect(formatFileSize('   ')).toBe('—')
    expect(formatFileSize(Number.NaN)).toBe('—')
    expect(formatFileSize(Number.POSITIVE_INFINITY)).toBe('—')
    expect(formatFileSize(-10)).toBe('—')
    expect(formatFileSize(true)).toBe('—')
    expect(formatFileSize({})).toBe('—')

    expect(formatFileSize(0)).toBe('0 B')
    expect(formatFileSize(-0)).toBe('0 B')
    expect(formatFileSize('0')).toBe('0 B')
    expect(formatFileSize(2048)).toBe('2.0 KB')
  })

  it('truncateFileName preserves extension and avoids splitting emoji surrogate pairs', () => {
    const truncated = truncateFileName('📘📘📘📘📘📘📘📘📘📘📘📘.pdf', 10)
    expect(truncated.endsWith('.pdf')).toBe(true)
    expect(truncated).not.toContain('\uFFFD')
  })

  it('formatTimeAgo supports deterministic referenceTime and Safari space-separated dates', () => {
    const refMs = new Date('2026-12-09T12:00:00Z').getTime()
    const fiveMinEarlier = new Date(refMs - 5 * 60 * 1000).toISOString()
    expect(formatTimeAgo(fiveMinEarlier, refMs)).toContain('5')

    // Space-separated SQL timestamp (Safari-safe via parseToDate)
    const result = formatTimeAgo('2026-12-09 11:55:00', new Date(2026, 11, 9, 12, 0, 0).getTime())
    expect(result).toContain('5')
  })

  it('toBackendDatetime emits timezone-aware UTC ISO string', () => {
    const iso = toBackendDatetime('2026-12-09T14:30')
    expect(iso).toMatch(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/)
  })
})

describe('Rule 1.3: Invalid API response vs Valid empty state & Error handler', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it('normalizeListResponse accepts valid empty states and throws ERR_INVALID_RESPONSE on malformed payloads', () => {
    expect(normalizeListResponse([])).toEqual({ items: [], total: 0 })
    expect(normalizeListResponse({ items: [], total: 0 })).toEqual({ items: [], total: 0 })

    for (const bad of [
      null,
      undefined,
      '<html>502 Bad Gateway</html>',
      { items: 'nope' },
      { items: [], total: -5 },
    ]) {
      expect(() => normalizeListResponse(bad)).toThrowError()
      try {
        normalizeListResponse(bad)
      } catch (err) {
        expect(err.code).toBe('ERR_INVALID_RESPONSE')
      }
    }
  })

  it('handleCommonError ignores ERR_CANCELED and distinguishes non-Axios runtime errors from network errors', () => {
    const errorSpy = vi.spyOn(ToastService, 'error').mockImplementation(() => {})

    handleCommonError({ code: 'ERR_CANCELED', name: 'CanceledError' })
    expect(errorSpy).not.toHaveBeenCalled()

    const invalidRespErr = Object.assign(new Error('Malformed payload'), {
      code: 'ERR_INVALID_RESPONSE',
    })
    handleCommonError(invalidRespErr)
    expect(errorSpy).toHaveBeenCalledTimes(1)
    const runtimeMsg = errorSpy.mock.calls[0][0]

    errorSpy.mockClear()
    handleCommonError({ isAxiosError: true, message: 'Network Error' })
    expect(errorSpy).toHaveBeenCalledTimes(1)
    const networkMsg = errorSpy.mock.calls[0][0]
    expect(runtimeMsg).not.toBe(networkMsg)
  })
})

describe('Checklist #2 & Section 8.4: ChatMessage XSS defense & Client upload validation', () => {
  it('blocks javascript: URIs, strips scripts, adds rel=noopener on links, and renders error messages as plain text', () => {
    const safeWrapper = mount(ChatMessage, {
      props: {
        message: {
          id: 'ai-xss',
          type: 'ai',
          content: '[click](javascript:alert(1)) and [docs](https://example.com)',
        },
      },
    })
    const html = safeWrapper.find('.chat-message__markdown').html()
    expect(html).not.toContain('javascript:')
    expect(html).toContain('https://example.com')
    expect(html).toContain('noopener')

    const errWrapper = mount(ChatMessage, {
      props: {
        message: {
          id: 'ai-err',
          type: 'ai',
          isError: true,
          content: '**Raw error** <img src=x onerror=alert(1)>',
        },
      },
    })
    expect(errWrapper.find('.chat-message__markdown').exists()).toBe(false)
    expect(errWrapper.text()).toContain('**Raw error** <img src=x onerror=alert(1)>')
  })

  it('validateClientUploadFile enforces allowlist extensions and 20MB limit', () => {
    expect(validateClientUploadFile({ name: 'lecture.pdf', size: 1024 })).toBeNull()
    expect(validateClientUploadFile({ name: 'photo.webp', size: 2048 })).toBeNull()
    expect(validateClientUploadFile({ name: 'shell.php', size: 128 })).not.toBeNull()
    expect(validateClientUploadFile({ name: 'xss.html', size: 128 })).not.toBeNull()
    expect(validateClientUploadFile({ name: 'empty.pdf', size: 0 })).not.toBeNull()
    expect(validateClientUploadFile({ name: 'huge.pdf', size: 25 * 1024 * 1024 })).not.toBeNull()
  })
})

describe('Checklist #15: i18n EN/VI key parity & vue-i18n@11 compilation safety (C1)', () => {
  it('en.js and vi.js define the exact same set of translation keys', () => {
    const enKeys = flattenKeys(enLocale).sort()
    const viKeys = flattenKeys(viLocale).sort()
    expect(enKeys).toEqual(viKeys)
  })

  it('compiles every single key in vi.js and en.js without vue-i18n@11 message syntax errors', () => {
    const testI18n = createI18n({
      legacy: false,
      locale: 'vi',
      fallbackLocale: 'en',
      messages: { vi: viLocale, en: enLocale },
    })
    const keys = flattenKeys(enLocale)
    for (const loc of ['vi', 'en']) {
      testI18n.global.locale.value = loc
      for (const key of keys) {
        expect(() => testI18n.global.t(key)).not.toThrow()
      }
      expect(testI18n.global.t('app.emailPlaceholder')).toBe('email@example.com')
      expect(testI18n.global.t('templates.variableHint')).toContain('{{')
    }
  })
})

describe('Audit Regressions: Auth Logout, 401 Refresh Queue, Strict Numbers, Safari Dates, Pure Colors', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.restoreAllMocks()
  })

  it('C2: authStore.logout sends string/null refreshToken with explicit Bearer header before clearing session', () => {
    const logoutSpy = vi.spyOn(AccountApi, 'logout').mockResolvedValue({})
    const authStore = useAuthStore()
    // Build a syntactically valid unexpired JWT payload
    const futureExp = Math.floor(Date.now() / 1000) + 3600
    const fakeJwt = `eyJhbGciOiJIUzI1NiJ9.${btoa(JSON.stringify({ sub: '1', exp: futureExp }))}.sig`
    authStore.setJwt(fakeJwt, 'refresh-tok-123')

    authStore.logout()

    expect(logoutSpy).toHaveBeenCalledTimes(1)
    expect(logoutSpy).toHaveBeenCalledWith('refresh-tok-123', {
      silentError: true,
      _explicitAuth: true,
      headers: { Authorization: `Bearer ${fakeJwt}` },
    })
    expect(authStore.jwt).toBeNull()
    expect(authStore.refreshToken).toBeNull()
  })

  it('C4: normalizeEventTypeOption maps backend lowercase event_type to canonical VSelect option', () => {
    expect(normalizeEventTypeOption('meeting')).toBe('Meeting')
    expect(normalizeEventTypeOption('EXAM')).toBe('Exam')
    expect(normalizeEventTypeOption('other')).toBe('Other')
    expect(normalizeEventTypeOption('')).toBe('Meeting')
  })

  it('C5: 401 refresh interceptor queues concurrent requests and refreshes only once', async () => {
    let token = 'expired-token'
    let refreshToken = 'valid-refresh'
    const tokenStorage = {
      get: () => token,
      getRefresh: () => refreshToken,
      clear: vi.fn(() => {
        token = null
        refreshToken = null
      }),
    }
    const onUnauthorized = vi.fn()
    const refreshAccessToken = vi.fn(async () => {
      token = 'fresh-token'
      return 'fresh-token'
    })

    const adapter = vi.fn(async (config) => {
      if (config.headers?.Authorization === 'Bearer expired-token') {
        const err = new Error('Unauthorized')
        err.isAxiosError = true
        err.config = config
        err.response = { status: 401, data: { detail: 'Expired' } }
        throw err
      }
      return {
        data: { ok: true, url: config.url },
        status: 200,
        statusText: 'OK',
        headers: {},
        config,
      }
    })

    const client = applyDefaultInterceptors(axios.create({ adapter }), {
      tokenStorage,
      authExemptPaths: ['/auth/login', '/auth/refresh'],
      refreshAccessToken,
      onUnauthorized,
    })

    const [r1, r2] = await Promise.all([client.get('/api/a'), client.get('/api/b')])
    expect(refreshAccessToken).toHaveBeenCalledTimes(1)
    expect(onUnauthorized).not.toHaveBeenCalled()
    expect(r1).toEqual({ ok: true, url: '/api/a' })
    expect(r2).toEqual({ ok: true, url: '/api/b' })
  })

  it('H2: strict numeric parser rejects null, empty strings, booleans, arrays, and negative numbers', () => {
    for (const bad of [null, undefined, '', '   ', false, true, [], {}, -1, Number.NaN, Infinity]) {
      expect(parseStrictNonNegativeNumber(bad)).toBeNull()
    }
    expect(parseStrictNonNegativeNumber(0)).toBe(0)
    expect(parseStrictNonNegativeNumber('0')).toBe(0)
    expect(parseStrictNonNegativeNumber(42)).toBe(42)

    expect(() => normalizeListResponse({ items: [], total: null })).toThrow()
    expect(() => normalizeListResponse({ items: [], total: '' })).toThrow()
    expect(() => normalizeListResponse({ items: [], total: false })).toThrow()
  })

  it('H3 & L2: parseToDate handles Safari fractional timestamps, rejects calendar rollover, and formatTimeAgo guards null referenceTime', () => {
    const parsed = parseToDate('2026-05-01 10:15:30.123456')
    expect(parsed).toBeInstanceOf(Date)
    expect(parsed.getFullYear()).toBe(2026)
    expect(parsed.getMonth()).toBe(4)
    expect(parsed.getDate()).toBe(1)
    expect(parsed.getMilliseconds()).toBe(123)

    expect(parseToDate('2026-02-31 10:00:00')).toBeNull()
    // Null referenceTime must fall back to Date.now(), not 0 (1970 epoch)
    const twoMinutesAgo = new Date(Date.now() - 2 * 60 * 1000).toISOString()
    expect(formatTimeAgo(twoMinutesAgo, null)).toContain('2')
  })

  it('M1: handleCommonError distinguishes ECONNABORTED timeout from generic network error', () => {
    const errorSpy = vi.spyOn(ToastService, 'error').mockImplementation(() => {})
    handleCommonError({ isAxiosError: true, code: 'ECONNABORTED', message: 'timeout' })
    const timeoutMsg = errorSpy.mock.calls[0][0]
    errorSpy.mockClear()
    handleCommonError({ isAxiosError: true, message: 'Network Error' })
    const networkMsg = errorSpy.mock.calls[0][0]
    expect(timeoutMsg).not.toBe(networkMsg)
  })

  it('M7: useEventColors.getColorByType is pure and does not write localStorage on read', () => {
    const setItemSpy = vi.spyOn(Storage.prototype, 'setItem')
    const { getColorByType } = useEventColors()
    const colorA = getColorByType('custom-seminar-type')
    const colorB = getColorByType('custom-seminar-type')
    expect(colorA).toBe(colorB)
    expect(setItemSpy).not.toHaveBeenCalled()
  })

  it('Auth fetchUser keeps session on transient 5xx/network error, clears on 401/403, and throws on malformed payload', async () => {
    const authStore = useAuthStore()
    const futureExp = Math.floor(Date.now() / 1000) + 3600
    const fakeJwt = `eyJhbGciOiJIUzI1NiJ9.${btoa(JSON.stringify({ sub: '1', exp: futureExp }))}.sig`
    authStore.setJwt(fakeJwt, 'refresh-tok-1')

    vi.spyOn(ProfileApi, 'getMe').mockRejectedValueOnce({
      isAxiosError: true,
      response: { status: 503 },
    })
    await expect(authStore.fetchUser()).rejects.toBeDefined()
    expect(authStore.jwt).toBe(fakeJwt)

    vi.spyOn(ProfileApi, 'getMe').mockResolvedValueOnce(null)
    await expect(authStore.fetchUser()).rejects.toMatchObject({ code: 'ERR_INVALID_RESPONSE' })
    expect(authStore.jwt).toBe(fakeJwt)

    vi.spyOn(ProfileApi, 'getMe').mockRejectedValueOnce({
      isAxiosError: true,
      response: { status: 401 },
    })
    await expect(authStore.fetchUser()).rejects.toBeDefined()
    expect(authStore.jwt).toBeNull()
  })

  it('Request interceptor refreshes Authorization header from tokenStorage unless _explicitAuth is set', async () => {
    let currentToken = 'token-v2'
    const tokenStorage = { get: () => currentToken }
    const seenHeaders = []
    const adapter = vi.fn(async (config) => {
      seenHeaders.push(config.headers?.Authorization)
      return { data: { ok: true }, status: 200, statusText: 'OK', headers: {}, config }
    })

    const client = applyDefaultInterceptors(axios.create({ adapter }), { tokenStorage })
    await client.get('/api/items', { headers: { Authorization: 'Bearer stale-token' } })
    await client.post(
      '/auth/logout',
      {},
      { _explicitAuth: true, headers: { Authorization: 'Bearer explicit-token' } },
    )
    currentToken = 'token-v3'
    await client.get('/api/items')

    expect(seenHeaders).toEqual(['Bearer token-v2', 'Bearer explicit-token', 'Bearer token-v3'])
  })

  it('GENERAL notification with general_status=sent is treated as unread', () => {
    const sentGeneral = normalizeNotification({
      id: 42,
      notification_type: 'general',
      title: 'System update',
      message: 'Scheduled maintenance',
      general_status: 'sent',
    })
    expect(sentGeneral.isRead).toBe(false)
    expect(isNotificationUnread({ notification_type: 'general', general_status: 'sent' })).toBe(
      true,
    )
    expect(isNotificationUnread({ notification_type: 'general', general_status: 'read' })).toBe(
      false,
    )
  })

  it('VInput, VSelect, and VTextarea generate unique DOM ids across sibling instances in the same app', () => {
    const testI18n = createI18n({
      legacy: false,
      locale: 'en',
      messages: { en: enLocale, vi: viLocale },
    })
    const wrapper = mount(
      {
        components: { VInput, VSelect, VTextarea },
        template: `
          <div>
            <VInput label="A" model-value="" />
            <VInput label="B" model-value="" />
            <VSelect label="C" :options="['x']" />
            <VSelect label="D" :options="['x']" />
            <VTextarea label="E" model-value="" />
            <VTextarea label="F" model-value="" />
          </div>
        `,
      },
      {
        global: {
          plugins: [testI18n],
          stubs: {
            VMenu: {
              template: '<div><slot name="activator" :props="{}" /><slot /></div>',
            },
          },
        },
      },
    )

    const inputs = wrapper.findAll('input')
    expect(inputs).toHaveLength(2)
    expect(inputs[0].attributes('id')).not.toBe(inputs[1].attributes('id'))

    const selectTriggers = wrapper.findAll('button.ui-select__trigger')
    expect(selectTriggers).toHaveLength(2)
    expect(selectTriggers[0].attributes('id')).not.toBe(selectTriggers[1].attributes('id'))

    const textareas = wrapper.findAll('textarea')
    expect(textareas).toHaveLength(2)
    expect(textareas[0].attributes('id')).not.toBe(textareas[1].attributes('id'))
  })

  it('parseContentDispositionFilename decodes RFC 5987 UTF-8 Vietnamese filenames', () => {
    const header =
      'attachment; filename="fallback.pdf"; filename*=UTF-8\'\'B%C3%A0i%20gi%E1%BA%A3ng%201.pdf'
    expect(parseContentDispositionFilename(header)).toBe('Bài giảng 1.pdf')
    expect(parseContentDispositionFilename('attachment; filename="notes.txt"')).toBe('notes.txt')
    expect(parseContentDispositionFilename('')).toBeNull()
  })

  it('Document & folder mappers distinguish missing size (—) from explicit zero (0 B)', () => {
    expect(mapDocumentItem({ id: 1, original_name: 'a.pdf', file_size: null }).displaySize).toBe(
      '—',
    )
    expect(mapDocumentItem({ id: 2, original_name: 'b.pdf', file_size: 0 }).displaySize).toBe('0 B')
    expect(mapFolderItem({ id: 3, name: 'F1', total_size: undefined }).displaySize).toBe('—')
    expect(mapFolderItem({ id: 4, name: 'F2', total_size: 0 }).displaySize).toBe('0 B')
  })

  it('formatTimeAgo returns — for missing input, parseToDate handles epoch ms, buildListParams clamps pagination, and chart month count is DST-safe', () => {
    expect(formatTimeAgo(null)).toBe('—')
    expect(formatTimeAgo('not-a-date')).toBe('—')

    const epoch = Date.UTC(2026, 4, 1, 12, 0, 0)
    expect(parseToDate(epoch)?.getTime()).toBe(epoch)
    expect(parseToDate(Number.NaN)).toBeNull()

    const clamped = buildListParams({ skip: -10, limit: 99999, search: '   ' })
    expect(clamped.skip).toBe(0)
    expect(clamped.limit).toBe(PAGINATION.MAX_LIMIT)
    expect(clamped.search).toBeUndefined()

    const dstPeriod = {
      value: '2026-10',
      startDate: new Date(2026, 9, 1, 0, 0, 0),
      endDate: new Date(2026, 9, 31, 23, 59, 59),
    }
    const chartData = generateDocumentsChartData([], 'month', [dstPeriod], '2026-10')
    expect(chartData.labels).toHaveLength(31)
  })

  it('useDirtyGuard tracks unsaved changes and blocks discard while saving', async () => {
    const isOpen = ref(true)
    const isSaving = ref(false)
    const state = ref({ name: 'Initial' })
    const confirmSpy = vi.spyOn(ConfirmService, 'warning').mockResolvedValue(true)

    const guard = useDirtyGuard(() => state.value, isOpen, isSaving)
    guard.captureSnapshot()
    expect(guard.isDirty.value).toBe(false)
    expect(await guard.confirmDiscardIfDirty()).toBe(true)
    expect(confirmSpy).not.toHaveBeenCalled()

    state.value = { name: 'Edited' }
    expect(guard.isDirty.value).toBe(true)
    isSaving.value = true
    expect(await guard.confirmDiscardIfDirty()).toBe(false)
    isSaving.value = false
    expect(await guard.confirmDiscardIfDirty()).toBe(true)
    expect(confirmSpy).toHaveBeenCalledTimes(1)
  })

  it('renderTemplateContent substitutes variables cleanly without altering missing placeholders', () => {
    const tpl = {
      content: 'Hello {{student}}, deadline is {{date}}.',
      variables: ['student', 'date'],
    }
    expect(renderTemplateContent(tpl, { student: 'An', date: '' })).toBe(
      'Hello An, deadline is {{date}}.',
    )
    expect(renderTemplateContent(tpl, { student: 'An', date: '2026-12-20' })).toBe(
      'Hello An, deadline is 2026-12-20.',
    )
  })
})
