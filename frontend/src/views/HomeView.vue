
<script setup>
import { ref } from 'vue'
import GameLauncher from '../components/GameLauncher.vue'

const launcher = ref(null)

function playGame() {
  launcher.value?.openLauncher()
}

const features = [
  {
    number: '01',
    title: 'SIMULTANEOUS PLANNING',
    description:
      'Plan your actions and experience simultaneous execution in a unique strategy system.'
  },
  {
    number: '02',
    title: 'UNIQUE CLASSES',
    description:
      'Discover nine character classes, each with its own role and gameplay identity.'
  },
  {
    number: '03',
    title: 'NEXUS INTELLIGENCE',
    description:
      'Explore game mechanics and character combinations with your personal AI advisor.'
  }
]
</script>

<template>
  <main class="home-page">

    <section class="hero">

      <div class="hero-grid"></div>
      <div class="hero-glow"></div>

      <div class="hero-content">

        <div class="hero-label">

          <span class="label-line"></span>

          NEXT GENERATION STRATEGY

        </div>

        <h1 class="hero-title">
          SYNCHRO-STRIKE
        </h1>

        <div class="hero-subtitle">
          NEXUS
        </div>

        <p class="hero-description">
          Plan together. Think ahead.
          Experience a new generation of
          simultaneous strategy.
        </p>

        <div class="hero-buttons">

          <button
            class="play-button"
            @click="playGame"
          >
            <span>▶</span>
            PLAY NOW
          </button>

          <RouterLink
            to="/advisor"
            class="secondary-button"
          >
            AI ADVISOR ↗
          </RouterLink>

        </div>

        <div class="hero-status">

          <span class="status-dot"></span>

          PROJECT PROTOTYPE

          <span class="status-divider"></span>

          PC PLATFORM

        </div>

      </div>

      <div class="hero-visual">

        <div class="visual-ring ring-outer"></div>
        <div class="visual-ring ring-middle"></div>
        <div class="visual-ring ring-inner"></div>

        <div class="visual-core">
          <span>N</span>
        </div>

        <div class="visual-label">
          NEXUS CORE // 001
        </div>

      </div>

    </section>

    <section class="features-section">

      <div class="section-label">
        // GAME OVERVIEW
      </div>

      <h2 class="section-title">
        THE NEXUS EXPERIENCE
      </h2>

      <div class="features-grid">

        <article
          v-for="feature in features"
          :key="feature.number"
          class="feature-card"
        >

          <div class="feature-number">
            {{ feature.number }}
          </div>

          <h3>{{ feature.title }}</h3>

          <p>{{ feature.description }}</p>

        </article>

      </div>

    </section>

    <section class="store-banner">

      <div>

        <div class="section-label">
          // PERSONALIZATION
        </div>

        <h2>MAKE IT YOUR NEXUS</h2>

        <p>
          Explore cosmetic items and customize
          your player collection.
        </p>

      </div>

      <RouterLink
        to="/store"
        class="secondary-button"
      >
        EXPLORE STORE →
      </RouterLink>

    </section>

    <GameLauncher ref="launcher" />

  </main>
</template>

<style scoped>
.home-page {
  max-width: 1400px;
  margin: 0 auto;
  padding: 30px 40px 60px;
}

.hero {
  position: relative;
  display: flex;
  align-items: center;
  min-height: 540px;
  padding: 60px;
  overflow: hidden;
  background: #080e17;
  border: 1px solid #203344;
}

.hero-grid {
  position: absolute;
  inset: 0;
  opacity: .15;
  background-image:
    linear-gradient(#16465a 1px, transparent 1px),
    linear-gradient(90deg, #16465a 1px, transparent 1px);
  background-size: 45px 45px;
  pointer-events: none;
}

.hero-glow {
  position: absolute;
  inset: 0;
  background:
    radial-gradient(
      ellipse at 80% 50%,
      rgba(0, 217, 255, .1),
      transparent 60%
    );
  pointer-events: none;
}

.hero-content {
  position: relative;
  z-index: 2;
  flex: 1;
}

.hero-label {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #00d9ff;
  font-size: 11px;
  letter-spacing: 3px;
}

.label-line {
  width: 30px;
  height: 1px;
  background: #00d9ff;
}

.hero-title {
  margin: 25px 0 0;
  color: #e6f7ff;
  font-size: clamp(36px, 4vw, 65px);
  font-weight: 900;
  letter-spacing: -1px;
  line-height: 1.1;
}

.hero-subtitle {
  color: #00d9ff;
  font-size: 75px;
  font-weight: 900;
  letter-spacing: 14px;
  line-height: 1.3;
}

.hero-description {
  max-width: 460px;
  margin: 25px 0;
  color: #8792a3;
  font-size: 16px;
  line-height: 1.8;
}

.hero-buttons {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-top: 30px;
}

.play-button {
  display: inline-flex;
  align-items: center;
  gap: 15px;
  padding: 18px 35px;
  background: #00d9ff;
  border: 1px solid #00d9ff;
  color: #071018;
  font-family: inherit;
  font-size: 14px;
  font-weight: 900;
  letter-spacing: 2px;
  cursor: pointer;
  transition: .2s;
}

.play-button:hover {
  background: #7cecff;
  box-shadow: 0 0 25px rgba(0, 217, 255, .2);
}

.secondary-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 18px 25px;
  background: transparent;
  border: 1px solid #314050;
  color: #b7cadb;
  text-decoration: none;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 2px;
  transition: .2s;
}

.secondary-button:hover {
  border-color: #00d9ff;
  color: #00d9ff;
}

.hero-status {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 35px;
  color: #64748b;
  font-size: 10px;
  letter-spacing: 2px;
}

.status-dot {
  width: 6px;
  height: 6px;
  background: #00d9ff;
  border-radius: 50%;
  box-shadow: 0 0 10px #00d9ff;
}

.status-divider {
  width: 1px;
  height: 12px;
  background: #314050;
}

.hero-visual {
  position: relative;
  display: grid;
  place-items: center;
  width: 340px;
  height: 340px;
  flex-shrink: 0;
}

.visual-ring {
  position: absolute;
  border: 1px solid #16465a;
}

.ring-outer {
  width: 300px;
  height: 300px;
  border-style: dashed;
  animation: rotate-core 45s linear infinite;
}

.ring-middle {
  width: 240px;
  height: 240px;
  animation: rotate-core 35s linear infinite reverse;
}

.ring-inner {
  width: 190px;
  height: 190px;
  transform: rotate(45deg);
}

.visual-core {
  display: grid;
  place-items: center;
  width: 135px;
  height: 135px;
  transform: rotate(45deg);
  background: #0c202c;
  border: 2px solid #00d9ff;
  box-shadow: 0 0 60px rgba(0, 217, 255, .15);
}

.visual-core span {
  transform: rotate(-45deg);
  color: #00d9ff;
  font-size: 80px;
  font-weight: 900;
}

.visual-label {
  position: absolute;
  bottom: -20px;
  color: #64748b;
  font-size: 10px;
  letter-spacing: 3px;
}

.features-section {
  margin-top: 55px;
}

.section-label {
  color: #00d9ff;
  font-size: 11px;
  letter-spacing: 3px;
}

.section-title {
  margin: 15px 0 25px;
  color: #e6f7ff;
  font-size: 27px;
  letter-spacing: 2px;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 18px;
}

.feature-card {
  padding: 30px;
  background: #0c1420;
  border: 1px solid #203344;
  transition: .2s;
}

.feature-card:hover {
  border-color: #00d9ff;
}

.feature-number {
  color: #00d9ff;
  font-size: 30px;
  font-weight: 800;
}

.feature-card h3 {
  margin: 20px 0 12px;
  color: #e6f7ff;
  font-size: 15px;
  letter-spacing: 1px;
}

.feature-card p {
  color: #8792a3;
  font-size: 14px;
  line-height: 1.8;
}

.store-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 25px;
  margin-top: 30px;
  padding: 35px;
  background: #0c1420;
  border: 1px solid #203344;
  border-left: 3px solid #ff3655;
}

.store-banner h2 {
  margin: 15px 0;
  color: #e6f7ff;
  font-size: 24px;
  letter-spacing: 2px;
}

.store-banner p {
  color: #8792a3;
  font-size: 14px;
}

@keyframes rotate-core {
  from {
    transform: rotate(0deg);
  }

  to {
    transform: rotate(360deg);
  }
}

@media (prefers-reduced-motion: reduce) {
  .visual-ring {
    animation: none;
  }
}
</style>
