
<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { apiRequest, saveToken } from '../api.js'

const router = useRouter()

const isRegister = ref(false)
const username = ref('')
const email = ref('')
const password = ref('')
const status = ref('')
const loading = ref(false)

function switchMode() {
  isRegister.value = !isRegister.value
  password.value = ''
  status.value = ''
}

async function submitForm() {
  if (loading.value) return

  loading.value = true
  status.value = ''

  try {
    const path = isRegister.value
      ? '/register'
      : '/login'

    const body = {
      email: email.value.trim(),
      password: password.value
    }

    if (isRegister.value) {
      body.username = username.value.trim()
    }

    const data = await apiRequest(path, 'POST', body)

    saveToken(data.access_token)

    password.value = ''

    router.push('/profile')

  } catch (error) {
    status.value = error.message

  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="page auth-page">

    <div class="auth-card">

      <p class="page-label">SYNCHRO-STRIKE NEXUS</p>

      <h1 class="auth-title">
        {{ isRegister ? 'Create Account' : 'Sign In' }}
      </h1>

      <p class="page-description">
        {{ isRegister
          ? 'Create your Synchro-Strike account.'
          : 'Welcome back to Nexus.'
        }}
      </p>

      <form class="auth-form" @submit.prevent="submitForm">

        <div v-if="isRegister" class="form-group">

          <label for="username">Username</label>

          <input
            id="username"
            v-model="username"
            type="text"
            placeholder="Your username"
            autocomplete="username"
            minlength="3"
            maxlength="30"
            required
          />

        </div>

        <div class="form-group">

          <label for="email">Email</label>

          <input
            id="email"
            v-model="email"
            type="email"
            placeholder="example@email.com"
            autocomplete="email"
            required
          />

        </div>

        <div class="form-group">

          <label for="password">Password</label>

          <input
            id="password"
            v-model="password"
            type="password"
            placeholder="Your password"
            :autocomplete="isRegister ? 'new-password' : 'current-password'"
            minlength="8"
            maxlength="128"
            required
          />

        </div>

        <button
          class="primary-button"
          type="submit"
          :disabled="loading"
        >
          {{ loading
            ? 'Please wait...'
            : isRegister
              ? 'Create Account'
              : 'Sign In'
          }}
        </button>

      </form>

      <p v-if="status" class="error-message">
        {{ status }}
      </p>

      <div class="auth-switch">

        <span>
          {{ isRegister
            ? 'Already have an account?'
            : "Don't have an account?"
          }}
        </span>

        <button
          type="button"
          @click="switchMode"
          :disabled="loading"
        >
          {{ isRegister ? 'Sign In' : 'Register' }}
        </button>

      </div>

    </div>

  </main>
</template>
