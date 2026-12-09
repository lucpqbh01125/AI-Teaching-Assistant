import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import VButton from '@/views/components/VButton/VButton.vue'
import ChatMessage from '@/views/sections/ChatBox/ChatMessage.vue'

describe('VButton', () => {
  it('renders label, emits click, and blocks clicks while loading', async () => {
    const wrapper = mount(VButton, {
      props: { label: 'Save Changes', variant: 'primary' },
    })

    expect(wrapper.text()).toContain('Save Changes')
    await wrapper.trigger('click')
    expect(wrapper.emitted('click')).toHaveLength(1)

    await wrapper.setProps({ loading: true })
    await wrapper.trigger('click')
    expect(wrapper.emitted('click')).toHaveLength(1)
  })
})

describe('ChatMessage', () => {
  it('renders sanitized Markdown for AI replies and displays source pills', () => {
    const wrapper = mount(ChatMessage, {
      props: {
        message: {
          id: 'ai-1',
          type: 'ai',
          content: '**Important:** Review chapter 2.<script>alert("xss")</script>',
          sources: ['syllabus.pdf'],
        },
      },
    })

    const html = wrapper.find('.chat-message__markdown').html()
    expect(html).toContain('<strong>Important:</strong>')
    expect(html).not.toContain('<script>')
    expect(wrapper.text()).toContain('syllabus.pdf')
  })
})
