import { ref, watch } from 'vue'
import { token } from './api'

const STORAGE_KEY = 'nexus_chat_session'

function loadMessages() {
  try {
    const saved = JSON.parse(
      sessionStorage.getItem(STORAGE_KEY) || 'null'
    )

    if (!saved || saved.token !== token.value) {
      return []
    }

    return Array.isArray(saved.messages)
      ? saved.messages
      : []
  } catch {
    return []
  }
}

export const messages = ref(loadMessages())
export const loading = ref(false)

watch(messages, (value) => {
  try {
    sessionStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({
        token: token.value,
        messages: value
      })
    )
  } catch {}
}, {
  deep: true,
  flush: 'sync'
})

watch(token, () => {
  messages.value = []
  sessionStorage.removeItem(STORAGE_KEY)
}, {
  flush: 'sync'
})