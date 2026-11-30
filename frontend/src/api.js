
import { ref } from 'vue'

const API_URL = 'http://127.0.0.1:8000/api'

export const token = ref(
  localStorage.getItem('nexus_token') || ''
)

export function saveToken(value) {
  token.value = value
  localStorage.setItem('nexus_token', value)
}

export function logout() {
  token.value = ''
  localStorage.removeItem('nexus_token')
}

export async function apiRequest(path, method = 'GET', body = null) {
  const headers = {
    'Content-Type': 'application/json'
  }

  if (token.value) {
    headers.Authorization = `Bearer ${token.value}`
  }

  const response = await fetch(`${API_URL}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined
  })

  const data = await response.json()

  if (!response.ok) {
    if (response.status === 401 && path === '/profile') {
      logout()
    }

    const error = new Error(
      typeof data.detail === 'string'
        ? data.detail
        : 'Request failed. Check your input.'
    )

    error.status = response.status

    throw error
  }

  return data
}
