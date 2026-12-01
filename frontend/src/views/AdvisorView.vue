<script setup>
import { ref, nextTick, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { apiRequest, token, logout } from '../api'
import { messages, loading } from '../chatSession'

const router = useRouter()

const input = ref('')
const error = ref('')
const chatWindow = ref(null)
const page = ref(null)
const pageHeight = ref(600)

let observer
let frame

function fitPage() {
  cancelAnimationFrame(frame)
  frame = requestAnimationFrame(() => {
    if (!page.value) return
    pageHeight.value = Math.max(0, Math.floor(
      window.innerHeight - page.value.getBoundingClientRect().top - 8
    ))
  })
}

onMounted(() => {
  fitPage()
  window.addEventListener('resize', fitPage)
  observer = new ResizeObserver(fitPage)
  if (page.value?.parentElement) observer.observe(page.value.parentElement)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', fitPage)
  observer?.disconnect()
  cancelAnimationFrame(frame)
})


const suggestions = [
  'Which class should I choose as a beginner?',
  'Recommend a balanced team composition',
  'Compare Ninja and Soldier',
  'How does simultaneous planning work?'
]

async function scrollToBottom() {
  await nextTick()

  if (chatWindow.value) {
    chatWindow.value.scrollTop =
      chatWindow.value.scrollHeight
  }
}

async function sendMessage(text = input.value) {
  const content = text.trim()

  if (!content || loading.value) return

  if (!token.value) {
    router.push('/login')
    return
  }

  error.value = ''
  input.value = ''

  messages.value.push({
    role: 'user',
    content
  })

  loading.value = true
  scrollToBottom()

  try {
    const response = await apiRequest(
      '/advisor/chat',
      'POST',
      {
        messages: messages.value.slice(-16)
      }
    )

    messages.value.push({
      role: 'assistant',
      content: response.reply
    })

  } catch (err) {
    messages.value.pop()
    input.value = content
    error.value = err.message

    if (err.status === 401) {
      logout()
      router.push('/login')
    }

  } finally {
    loading.value = false
    scrollToBottom()
  }
}

function clearChat() {
  if (loading.value) return

  messages.value = []
  input.value = ''
  error.value = ''
}
</script>

<template>
  <main ref="page" class="nexus-advisor-page" :style="{ height: pageHeight + 'px' }">

    <div class="nexus-page-heading">
      <div class="nexus-eyebrow">
        INTELLIGENCE SYSTEM / NEXUS NETWORK
      </div>

      <h1>AI Advisor</h1>

      <p>
        Your intelligent companion in Synchro-Strike Nexus.
      </p>
    </div>

    <section class="nexus-chat">

      <header class="nexus-chat-header">

        <div class="nexus-ai-avatar">N</div>

        <div class="nexus-ai-info">
          <h3>NEXUS AI</h3>

          <span class="nexus-online">
            <i></i>
            AI ASSISTANT
          </span>
        </div>

        <button
          class="nexus-clear-button"
          :disabled="loading"
          @click="clearChat"
        >
          Clear Chat
        </button>

      </header>

      <div
        ref="chatWindow"
        class="nexus-chat-window"
      >

        <div
          v-if="messages.length === 0"
          class="nexus-welcome"
        >

          <div class="nexus-welcome-symbol">
            <span>N</span>
          </div>

          <div class="nexus-eyebrow">
            INTELLIGENCE MODULE
          </div>

          <h2>Welcome to NEXUS AI</h2>

          <p>
            Explore character classes, discover team
            compositions and learn the mechanics of
            Synchro-Strike Nexus.
          </p>

          <div class="nexus-suggestions">

            <button
              v-for="(suggestion, index) in suggestions"
              :key="suggestion"
              @click="sendMessage(suggestion)"
            >
              <span class="suggestion-number">
                0{{ index + 1 }}
              </span>

              <span>{{ suggestion }}</span>

              <span class="suggestion-arrow">↗</span>
            </button>

          </div>
        </div>

        <div
          v-for="(message, index) in messages"
          :key="index"
          class="nexus-message"
          :class="message.role"
        >

          <div class="nexus-message-avatar">
            {{ message.role === 'user' ? 'U' : 'N' }}
          </div>

          <div class="nexus-message-main">

            <div class="nexus-message-name">
              {{ message.role === 'user'
                ? 'YOU'
                : 'NEXUS AI' }}
            </div>

            <div class="nexus-message-text">
              {{ message.content }}
            </div>

          </div>
        </div>

        <div
          v-if="loading"
          class="nexus-message assistant"
        >
          <div class="nexus-message-avatar">N</div>

          <div class="nexus-message-main">

            <div class="nexus-message-name">
              NEXUS AI
            </div>

            <div class="nexus-message-text nexus-typing">
              <span></span>
              <span></span>
              <span></span>
            </div>

          </div>
        </div>

      </div>

      <footer class="nexus-chat-footer">

        <div v-if="error" class="nexus-chat-error">
          {{ error }}
        </div>

        <form
          class="nexus-input-row"
          @submit.prevent="sendMessage()"
        >

          <input
            v-model="input"
            type="text"
            maxlength="2000"
            placeholder="Ask NEXUS AI anything..."
            :disabled="loading"
          />

          <button
            type="submit"
            class="nexus-send-button"
            :disabled="loading || !input.trim()"
          >
            {{ loading ? 'PROCESSING' : 'SEND ↗' }}
          </button>

        </form>

        <div class="nexus-disclaimer">
          NEXUS AI may make mistakes.
          Game information is subject to change.
        </div>

      </footer>

    </section>

  </main>
</template>

<style scoped>
.nexus-advisor-page {
  width: 100%;
  max-width: 1600px;
  margin: 0 auto;
  padding: 8px 32px 8px;
  display: flex;
  flex-direction: column;
  min-height: 0;
  overflow: hidden;
  box-sizing: border-box;
  color: #edf5ff;
}

.nexus-page-heading {
  margin-bottom: 10px;
  flex-shrink: 0;
}

.nexus-eyebrow {
  color: #00d9ff;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 3px;
}

.nexus-page-heading h1 {
  font-size: 30px;
  margin: 3px 0;
  letter-spacing: -1px;
}

.nexus-page-heading p {
  color: #8598ad;
  margin: 0;
  font-size: 14px;
}

.nexus-chat {
  width: 100%;
  flex: 1 1 0;
  height: auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
  background: #080e18;
  border: 1px solid #233c50;
  box-shadow:
    0 0 40px #00d9ff08,
    inset 0 0 70px #00d9ff03;
  overflow: hidden;
  box-sizing: border-box;
}

.nexus-chat-header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 8px 20px;
  background: linear-gradient(
    110deg,
    #102336,
    #0a111d
  );
  border-bottom: 1px solid #233c50;
  flex-shrink: 0;
}

.nexus-ai-avatar {
  width: 38px;
  height: 38px;
  display: grid;
  place-items: center;
  color: #00d9ff;
  background: #00d9ff0d;
  border: 1px solid #00d9ff80;
  font-size: 24px;
  font-weight: 800;
  box-shadow: 0 0 20px #00d9ff15;
}

.nexus-ai-info {
  flex: 1;
}

.nexus-ai-info h3 {
  margin: 0 0 6px;
  font-size: 17px;
  letter-spacing: 2px;
}

.nexus-online {
  display: flex;
  align-items: center;
  gap: 7px;
  color: #00d9ff;
  font-size: 10px;
  letter-spacing: 2px;
}

.nexus-online i {
  width: 7px;
  height: 7px;
  background: #00d9ff;
  border-radius: 50%;
  box-shadow: 0 0 10px #00d9ff;
}

.nexus-clear-button {
  padding: 10px 18px;
  background: transparent;
  border: 1px solid #35495e;
  color: #9baec3;
  cursor: pointer;
  transition: 0.2s;
}

.nexus-clear-button:hover {
  color: #00d9ff;
  border-color: #00d9ff;
}

.nexus-chat-window {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 12px 24px;
  background-image:
    radial-gradient(
      ellipse at 50% 0%,
      #00d9ff08,
      transparent 65%
    ),
    linear-gradient(
      #ffffff02 1px,
      transparent 1px
    ),
    linear-gradient(
      90deg,
      #ffffff02 1px,
      transparent 1px
    );
  background-size: auto, 40px 40px, 40px 40px;
}

.nexus-chat-window::-webkit-scrollbar {
  width: 6px;
}

.nexus-chat-window::-webkit-scrollbar-thumb {
  background: #24485e;
}

.nexus-welcome {
  width: 100%;
  min-height: 100%;
  max-width: 1000px;
  margin: auto;
  padding: 10px 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  text-align: center;
}

.nexus-welcome-symbol {
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  transform: rotate(45deg);
  border: 1px solid #00d9ff;
  background: #00d9ff0d;
  box-shadow: 0 0 35px #00d9ff20;
  margin-bottom: 16px;
  flex-shrink: 0;
}

.nexus-welcome-symbol span {
  transform: rotate(-45deg);
  color: #00d9ff;
  font-size: 24px;
  font-weight: 800;
}

.nexus-welcome h2 {
  font-size: 24px;
  margin: 5px 0;
}

.nexus-welcome p {
  color: #8fa3b8;
  line-height: 1.7;
  max-width: 600px;
  margin: 0 0 12px;
  font-size: 13px;
}

.nexus-suggestions {
  width: 100%;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}

.nexus-suggestions button {
  display: flex;
  align-items: center;
  gap: 14px;
  min-height: 40px;
  padding: 8px 12px;
  text-align: left;
  color: #d9e7f4;
  font-size: 14px;
  line-height: 1.5;
  white-space: normal;
  background: #0c1825;
  border: 1px solid #254054;
  cursor: pointer;
  transition: 0.2s;
}

.nexus-suggestions button:hover {
  border-color: #00d9ff;
  background: #10283a;
  box-shadow: 0 0 18px #00d9ff12;
}

.suggestion-number {
  color: #00d9ff;
  font-size: 12px;
  font-weight: 700;
}

.suggestion-arrow {
  color: #00d9ff;
  margin-left: auto;
}

/* MESSAGES */

.nexus-message {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  width: 100%;
  margin: 0 auto 26px;
}

.nexus-message-main {
  flex: 0 1 auto;
  min-width: 0;
  max-width: 78%;
}

.nexus-message-avatar {
  width: 40px;
  height: 40px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  font-size: 17px;
  font-weight: 800;
}

.nexus-message-name {
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 2px;
  margin-bottom: 8px;
}

.nexus-message-text {
  padding: 16px 20px;
  font-size: 15px;
  line-height: 1.75;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  border-radius: 3px;
}

/* AI: BLUE AND LEFT */

.nexus-message.assistant {
  flex-direction: row;
  justify-content: flex-start;
}

.assistant .nexus-message-avatar {
  color: #00d9ff;
  background: #00d9ff12;
  border: 1px solid #00d9ff60;
}

.assistant .nexus-message-name {
  color: #00d9ff;
}

.assistant .nexus-message-text {
  background: linear-gradient(
    135deg,
    #10283b,
    #0b1827
  );
  border: 1px solid #00d9ff35;
  border-left: 3px solid #00d9ff;
  color: #e0efff;
}

/* USER: RED AND RIGHT */

.nexus-message.user {
  flex-direction: row-reverse;
  justify-content: flex-start;
}

.user .nexus-message-avatar {
  color: #ff3655;
  background: #ff365515;
  border: 1px solid #ff365560;
}

.user .nexus-message-name {
  color: #ff3655;
  text-align: right;
}

.user .nexus-message-text {
  background: linear-gradient(
    135deg,
    #21131f,
    #30151e
  );
  border: 1px solid #ff365540;
  border-right: 3px solid #ff3655;
  color: #f5e5e9;
}

/* TYPING */

.nexus-typing {
  display: flex;
  align-items: center;
  gap: 6px;
  min-height: 20px;
}

.nexus-typing span {
  width: 7px;
  height: 7px;
  background: #00d9ff;
  border-radius: 50%;
  animation: nexus-pulse 1.2s infinite;
}

.nexus-typing span:nth-child(2) {
  animation-delay: 0.2s;
}

.nexus-typing span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes nexus-pulse {
  0%, 100% {
    opacity: 0.25;
  }

  50% {
    opacity: 1;
  }
}

/* INPUT */

.nexus-chat-footer {
  padding: 10px 20px 8px;
  border-top: 1px solid #233c50;
  background: #0a121e;
  flex-shrink: 0;
}

.nexus-input-row {
  display: flex;
  gap: 12px;
}

.nexus-input-row input {
  flex: 1;
  min-width: 0;
  height: 68px;
  min-height: 68px;
  padding: 0 18px;
  color: #edf5ff;
  background: #060c15;
  border: 1px solid #294256;
  outline: none;
  font-size: 15px;
  box-sizing: border-box;
}

.nexus-input-row input:focus {
  border-color: #00d9ff;
  box-shadow: 0 0 15px #00d9ff10;
}

.nexus-send-button {
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  align-self: center;
  text-align: center !important;

  width: 200px;
  min-width: 200px;
  height: 68px;
  min-height: 68px;
  flex-shrink: 0;

  padding: 0 !important;
  margin: 0 !important;
  box-sizing: border-box;

  background: #00d9ff;
  color: #041018;
  border: 1px solid #00d9ff;

  font-size: 18px;
  font-weight: 900;
  line-height: 1 !important;
  letter-spacing: 2px;

  cursor: pointer;
  box-shadow: 0 0 20px #00d9ff20;
  transition: 0.2s ease;
}

.nexus-send-button:hover:not(:disabled) {
  background: #40e5ff;
  box-shadow: 0 0 25px #00d9ff50;
}

.nexus-send-button:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.nexus-send-button:hover:not(:disabled) {
  box-shadow: 0 0 25px #00d9ff50;
}

button:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.nexus-disclaimer {
  margin-top: 6px;
  color: #62768c;
  text-align: center;
  font-size: 11px;
}

.nexus-chat-error {
  color: #ff3655;
  margin-bottom: 12px;
  font-size: 13px;
}
@media (max-height: 800px) {
  .nexus-welcome-symbol { display: none; }
  .nexus-welcome { padding: 4px 0; }
  .nexus-page-heading p { display: none; }
  .nexus-chat-window { padding: 8px 20px; }
}
</style>