
<script setup>
import { ref, computed, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { apiRequest, token, logout } from '../api.js'

const router = useRouter()

const opened = ref(false)
const loading = ref(false)
const completed = ref(false)
const progress = ref(0)
const username = ref('')
const error = ref('')

let timer = null
let runId = 0

const stages = [
  { name: 'Player authentication', progress: 20 },
  { name: 'Connecting to Nexus', progress: 40 },
  { name: 'Loading game resources', progress: 65 },
  { name: 'Synchronizing player profile', progress: 85 },
  { name: 'Initializing game client', progress: 100 }
]

const currentStage = computed(() => {
  if (completed.value) {
    return 'CLIENT READY'
  }

  const stage = stages.find(
    item => progress.value < item.progress
  )

  return stage
    ? stage.name
    : 'Initialization complete'
})

function stopTimer() {
  if (timer !== null) {
    clearInterval(timer)
    timer = null
  }
}

function resetLauncher() {
  runId++
  stopTimer()

  loading.value = false
  completed.value = false
  progress.value = 0
  username.value = ''
  error.value = ''
}

async function openLauncher() {
  if (!token.value) {
    router.push('/login')
    return
  }

  resetLauncher()
  opened.value = true

  await initializeClient()
}

async function initializeClient() {
  if (loading.value) return

  const currentRun = ++runId

  loading.value = true
  completed.value = false
  progress.value = 0
  error.value = ''

  try {
    const profile = await apiRequest('/profile')

    if (currentRun !== runId) return

    username.value =
      profile.user?.username ||
      profile.username ||
      'Player'

    progress.value = 20

    timer = setInterval(() => {
      if (currentRun !== runId) {
        stopTimer()
        return
      }

      progress.value = Math.min(
        progress.value + 1,
        100
      )

      if (progress.value >= 100) {
        stopTimer()
        loading.value = false
        completed.value = true
      }
    }, 65)

  } catch (err) {
    if (currentRun !== runId) return

    loading.value = false
    error.value = err.message

    if (err.status === 401) {
      logout()
      closeLauncher()
      router.push('/login')
    }
  }
}

function closeLauncher() {
  resetLauncher()
  opened.value = false
}

onUnmounted(() => {
  runId++
  stopTimer()
})

defineExpose({
  openLauncher
})
</script>

<template>
  <Teleport to="body">

    <Transition name="launcher">

      <div
        v-if="opened"
        class="launcher-overlay"
        @click.self="closeLauncher"
        @keydown.esc="closeLauncher"
      >

        <section
          class="launcher-window"
          role="dialog"
          aria-modal="true"
          aria-label="Nexus Game Launcher"
        >

          <div class="launcher-top">

            <div class="client-label">
              <span class="online-dot"></span>
              NEXUS // GAME CLIENT
            </div>

            <button
              class="close-button"
              aria-label="Close launcher"
              @click="closeLauncher"
            >
              ×
            </button>

          </div>

          <div class="launcher-content">

            <div class="logo-container">

              <div class="logo-ring ring-one"></div>
              <div class="logo-ring ring-two"></div>

              <div class="nexus-logo">
                <span>N</span>
              </div>

            </div>

            <div class="game-title">
              SYNCHRO-STRIKE
            </div>

            <div class="game-subtitle">
              N E X U S
            </div>

            <div
              v-if="username"
              class="player-name"
            >
              PLAYER // {{ username }}
            </div>

            <div class="stage-list">

              <div
                v-for="stage in stages"
                :key="stage.name"
                class="stage-item"
                :class="{
                  done: progress >= stage.progress
                }"
              >

                <span>{{ stage.name }}</span>

                <span class="stage-indicator">
                  {{
                    progress >= stage.progress
                      ? '✓'
                      : '○'
                  }}
                </span>

              </div>

            </div>

            <div class="progress-info">

              <span>{{ currentStage }}</span>

              <span>{{ progress }}%</span>

            </div>

            <div class="progress-track">

              <div
                class="progress-fill"
                :style="{
                  width: progress + '%'
                }"
              ></div>

            </div>

            <div
              v-if="error"
              class="launcher-error"
            >
              {{ error }}
            </div>

            <div
              v-if="completed"
              class="success-panel"
            >

              <div class="success-title">
                ✓ INITIALIZATION COMPLETE
              </div>

              <p>
                Nexus client simulation completed.
                The actual game client is not connected.
              </p>

            </div>

            <button
              v-if="completed"
              class="launcher-button"
              @click="closeLauncher"
            >
              RETURN TO NEXUS →
            </button>

            <button
              v-else-if="error"
              class="launcher-button"
              @click="initializeClient"
            >
              RETRY CONNECTION
            </button>

            <button
              v-else
              class="cancel-button"
              @click="closeLauncher"
            >
              CANCEL INITIALIZATION
            </button>

          </div>

          <div class="launcher-footer">

            <span>BUILD 0.1.0</span>

            <span>DEMONSTRATION CLIENT</span>

            <span>SSN SYSTEM</span>

          </div>

        </section>

      </div>

    </Transition>

  </Teleport>
</template>

<style scoped>
.launcher-overlay {
  position: fixed;
  inset: 0;
  z-index: 9999;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(2, 5, 10, .88);
  backdrop-filter: blur(10px);
}

.launcher-window {
  width: 620px;
  max-height: 95vh;
  overflow-y: auto;
  background: #080e17;
  border: 1px solid #00d9ff;
  color: #e6f7ff;
  box-shadow:
    0 0 60px rgba(0, 217, 255, .12),
    0 30px 100px rgba(0, 0, 0, .7);
  font-family: inherit;
}

.launcher-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 15px 22px;
  border-bottom: 1px solid #203344;
  background: #0c1420;
}

.client-label {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #00d9ff;
  font-size: 11px;
  letter-spacing: 2px;
}

.online-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #00d9ff;
  box-shadow: 0 0 12px #00d9ff;
}

.close-button {
  background: transparent;
  border: none;
  color: #8792a3;
  font-size: 28px;
  cursor: pointer;
}

.close-button:hover {
  color: #ff3655;
}

.launcher-content {
  padding: 35px 50px;
  text-align: center;
}

.logo-container {
  position: relative;
  display: grid;
  place-items: center;
  width: 130px;
  height: 130px;
  margin: 0 auto 25px;
}

.nexus-logo {
  display: grid;
  place-items: center;
  width: 76px;
  height: 76px;
  transform: rotate(45deg);
  border: 2px solid #00d9ff;
  background: #0c202c;
  box-shadow: 0 0 30px rgba(0, 217, 255, .2);
}

.nexus-logo span {
  transform: rotate(-45deg);
  color: #00d9ff;
  font-size: 44px;
  font-weight: 900;
}

.logo-ring {
  position: absolute;
  border: 1px solid #16465a;
}

.ring-one {
  width: 112px;
  height: 112px;
  animation: rotate-ring 15s linear infinite;
}

.ring-two {
  width: 125px;
  height: 125px;
  border-style: dashed;
  animation: rotate-ring 25s linear infinite reverse;
}

.game-title {
  color: #e6f7ff;
  font-size: 32px;
  font-weight: 900;
  letter-spacing: 4px;
}

.game-subtitle {
  margin-top: 8px;
  color: #00d9ff;
  font-size: 19px;
  font-weight: 700;
  letter-spacing: 8px;
}

.player-name {
  margin-top: 20px;
  color: #8792a3;
  font-size: 12px;
  letter-spacing: 2px;
}

.stage-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
  margin: 30px 0;
}

.stage-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: #64748b;
  font-size: 13px;
  text-align: left;
  transition: color .3s;
}

.stage-item.done {
  color: #00d9ff;
}

.stage-indicator {
  font-size: 17px;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  margin-bottom: 10px;
  color: #00d9ff;
  font-size: 11px;
  letter-spacing: 1px;
  text-transform: uppercase;
}

.progress-track {
  height: 5px;
  background: #203344;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: #00d9ff;
  box-shadow: 0 0 15px #00d9ff;
  transition: width .1s linear;
}

.success-panel {
  margin-top: 25px;
  padding: 16px;
  background: rgba(0, 217, 255, .05);
  border: 1px solid #16465a;
}

.success-title {
  color: #00d9ff;
  font-size: 13px;
  letter-spacing: 1px;
}

.success-panel p {
  color: #8792a3;
  font-size: 12px;
  line-height: 1.7;
  margin: 10px 0 0;
}

.launcher-button {
  width: 100%;
  padding: 16px;
  margin-top: 22px;
  background: #00d9ff;
  border: 1px solid #00d9ff;
  color: #071018;
  font-family: inherit;
  font-weight: 800;
  letter-spacing: 2px;
  cursor: pointer;
}

.launcher-button:hover {
  background: #7cecff;
}

.cancel-button {
  margin-top: 25px;
  padding: 12px 20px;
  background: transparent;
  border: 1px solid #422530;
  color: #ff3655;
  font-size: 11px;
  letter-spacing: 2px;
  cursor: pointer;
}

.cancel-button:hover {
  background: rgba(255, 54, 85, .08);
}

.launcher-error {
  margin-top: 20px;
  color: #ff3655;
  font-size: 13px;
}

.launcher-footer {
  display: flex;
  justify-content: space-between;
  padding: 15px 22px;
  border-top: 1px solid #203344;
  background: #0c1420;
  color: #64748b;
  font-size: 9px;
  letter-spacing: 1px;
}

.launcher-enter-active,
.launcher-leave-active {
  transition: opacity .25s;
}

.launcher-enter-from,
.launcher-leave-to {
  opacity: 0;
}

@keyframes rotate-ring {
  from {
    transform: rotate(0deg);
  }

  to {
    transform: rotate(360deg);
  }
}

@media (prefers-reduced-motion: reduce) {
  .logo-ring {
    animation: none;
  }
}
</style>
