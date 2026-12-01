<script setup>
import {
  RouterLink,
  RouterView,
  useRouter
} from 'vue-router'

import { token, logout } from './api.js'

const router = useRouter()

function signOut() {
  logout()
  router.push('/login')
}
</script>

<template>
  <div class="website">

    <header class="header">

      <RouterLink to="/" class="logo">
        SYNCHRO<span>STRIKE</span>
        <small>NEXUS</small>
      </RouterLink>

      <nav class="navigation">

        <RouterLink to="/">Home</RouterLink>

        <RouterLink to="/store">Store</RouterLink>

        <RouterLink to="/advisor">AI Advisor</RouterLink>

        <RouterLink to="/predictor">Squad Predictor</RouterLink>

        <RouterLink to="/profile">Profile</RouterLink>

      </nav>

      <button
        v-if="token"
        class="secondary-button"
        @click="signOut"
      >
        Sign Out
      </button>

      <RouterLink
        v-else
        to="/login"
        class="secondary-button"
      >
        Sign In
      </RouterLink>

    </header>

    <RouterView />

    <footer class="footer">
      <span>© 2026 Synchro-Strike Nexus</span>
      <span>University Project</span>
    </footer>

  </div>
</template>