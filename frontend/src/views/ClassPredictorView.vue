 
<script setup>
import { ref, onMounted } from 'vue'
import { apiRequest } from '../api.js'

const classes = [
  'Soldier',
  'Sniper',
  'Shield',
  'Ninja',
  'Trapper',
  'Medic',
  'Annihilator',
  'Liquidator',
  'Engineer'
]

const playstyles = [
  {
    name: 'Balanced',
    symbol: 'BL',
    description: 'Versatile squad composition'
  },
  {
    name: 'Aggressive',
    symbol: 'AG',
    description: 'Action-oriented gameplay'
  },
  {
    name: 'Defensive',
    symbol: 'DF',
    description: 'Protection and durability'
  },
  {
    name: 'Mobile',
    symbol: 'MB',
    description: 'Speed and flexibility'
  },
  {
    name: 'Support',
    symbol: 'SP',
    description: 'Team-oriented gameplay'
  },
  {
    name: 'Technical',
    symbol: 'TC',
    description: 'Advanced class mechanics'
  }
]

const attributes = [
  { key: 'mobility', name: 'Mobility' },
  { key: 'support', name: 'Support' },
  { key: 'defense', name: 'Defense' },
  { key: 'technical', name: 'Technical' },
  { key: 'precision', name: 'Precision' },
  { key: 'control', name: 'Control' }
]

const symbols = {
  Soldier: 'SL',
  Sniper: 'SN',
  Shield: 'SH',
  Ninja: 'NJ',
  Trapper: 'TR',
  Medic: 'MD',
  Annihilator: 'AN',
  Liquidator: 'LQ',
  Engineer: 'EN'
}

const enemy = ref([
  'Soldier',
  'Sniper',
  'Shield',
  'Medic'
])

const selectedStyle = ref('Balanced')
const result = ref(null)
const metrics = ref(null)
const loading = ref(false)
const online = ref(false)
const error = ref('')

function clearResult() {
  result.value = null
  error.value = ''
}

function selectStyle(style) {
  selectedStyle.value = style
  clearResult()
}

function randomizeEnemy() {
  enemy.value = Array.from(
    { length: 4 },
    () => classes[Math.floor(Math.random() * classes.length)]
  )

  clearResult()
}

function reset() {
  enemy.value = [
    'Soldier',
    'Sniper',
    'Shield',
    'Medic'
  ]

  selectedStyle.value = 'Balanced'
  clearResult()
}

async function loadModelInfo() {
  try {
    const health = await apiRequest('/ml/health')
    online.value = health.status === 'online'
  } catch {
    online.value = false
  }

  try {
    metrics.value = await apiRequest('/ml/metrics')
  } catch {
    metrics.value = null
  }
}

async function generateSquad() {
  if (loading.value) return

  loading.value = true
  error.value = ''
  result.value = null

  try {
    result.value = await apiRequest(
      '/ml/predict',
      'POST',
      {
        enemy: [...enemy.value],
        playstyle: selectedStyle.value
      }
    )

    online.value = true
  } catch (err) {
    error.value = err.message || 'Unable to generate squad'
  } finally {
    loading.value = false
  }
}

function formatNumber(value) {
  return Number(value).toLocaleString('en-US')
}

function formatScore(value) {
  return Number(value).toFixed(2)
}

onMounted(loadModelInfo)
</script>

<template>
  <main class="squad-page">

    <section class="page-heading">
      <div>
        <div class="eyebrow">
          NEXUS // MACHINE LEARNING
        </div>

        <h1>SQUAD <span>PREDICTOR</span></h1>

        <p>
          Generate a personalized squad using
          the NEXUS machine learning engine.
        </p>
      </div>

      <div
        class="system-status"
        :class="{ offline: !online }"
      >
        <span class="status-dot"></span>
        {{ online ? 'ML ENGINE ONLINE' : 'ML ENGINE OFFLINE' }}
      </div>
    </section>

    <section v-if="metrics" class="metrics-grid">

      <div class="metric-card">
        <span>TRAINING DATASET</span>
        <strong>{{ formatNumber(metrics.dataset_size) }}</strong>
        <small>Synthetic samples</small>
      </div>

      <div class="metric-card">
        <span>MODEL R² SCORE</span>
        <strong>{{ Number(metrics.r2_score).toFixed(3) }}</strong>
        <small>Coefficient of determination</small>
      </div>

      <div class="metric-card">
        <span>POSSIBLE SQUADS</span>
        <strong>495</strong>
        <small>Unique combinations</small>
      </div>

      <div class="metric-card">
        <span>DECISION TREES</span>
        <strong>{{ metrics.estimators }}</strong>
        <small>Random Forest Regressor</small>
      </div>

    </section>

    <section class="configuration-panel">

      <div class="section-heading">
        <div>
          <span class="section-number red">01</span>
          <h2>ENEMY SQUAD</h2>
        </div>

        <button
          class="outline-button red-button"
          :disabled="loading"
          @click="randomizeEnemy"
        >
          RANDOMIZE
        </button>
      </div>

      <p class="section-description">
        Configure all four enemy units.
        Duplicate classes are allowed.
      </p>

      <div class="enemy-grid">

        <div
          v-for="(character, index) in enemy"
          :key="index"
          class="enemy-card"
        >
          <div class="unit-label">
            ENEMY UNIT 0{{ index + 1 }}
          </div>

          <div class="character-display enemy-display">
            <div class="character-symbol">
              {{ symbols[character] }}
            </div>
          </div>

          <div class="character-name">
            {{ character }}
          </div>

          <select
            v-model="enemy[index]"
            :disabled="loading"
            @change="clearResult"
          >
            <option
              v-for="className in classes"
              :key="className"
              :value="className"
            >
              {{ className }}
            </option>
          </select>
        </div>

      </div>

      <div class="panel-divider"></div>

      <div class="section-heading">
        <div>
          <span class="section-number">02</span>
          <h2>PREFERRED PLAYSTYLE</h2>
        </div>
      </div>

      <p class="section-description">
        Select your preferred gameplay experience.
      </p>

      <div class="playstyle-grid">

        <button
          v-for="style in playstyles"
          :key="style.name"
          class="playstyle-card"
          :class="{ selected: selectedStyle === style.name }"
          :disabled="loading"
          @click="selectStyle(style.name)"
        >
          <div class="style-symbol">
            {{ style.symbol }}
          </div>

          <div class="style-content">
            <strong>{{ style.name }}</strong>
            <small>{{ style.description }}</small>
          </div>

          <div class="selection-indicator"></div>
        </button>

      </div>

      <div class="action-row">

        <button
          class="outline-button reset-button"
          :disabled="loading"
          @click="reset"
        >
          RESET
        </button>

        <button
          class="generate-button"
          :disabled="loading"
          @click="generateSquad"
        >
          <span v-if="loading" class="loader"></span>

          {{
            loading
              ? 'ANALYZING 495 SQUADS...'
              : 'GENERATE SQUAD'
          }}
        </button>

      </div>

      <div v-if="error" class="error-message">
        {{ error }}
      </div>

    </section>

    <section class="results-panel">

      <div class="section-heading">
        <div>
          <span class="section-number">03</span>
          <h2>ML RECOMMENDATIONS</h2>
        </div>

        <span v-if="result" class="evaluation-label">
          {{ result.evaluated_squads }} SQUADS EVALUATED
        </span>
      </div>

      <div v-if="loading" class="empty-state">
        <div class="loading-orbit"></div>
        <h3>ANALYZING SQUADS</h3>
        <p>Processing candidate compositions...</p>
      </div>

      <div v-else-if="!result" class="empty-state">
        <div class="empty-symbol">ML</div>
        <h3>AWAITING CONFIGURATION</h3>
        <p>
          Configure the enemy squad and select a playstyle
          to generate recommendations.
        </p>
      </div>

      <template v-else>

        <article
          v-for="recommendation in result.recommendations"
          :key="recommendation.rank"
          class="recommendation-card"
          :class="{ best: recommendation.rank === 1 }"
        >

          <div class="recommendation-heading">

            <div>
              <div class="rank-label">
                {{
                  recommendation.rank === 1
                    ? 'PRIMARY RECOMMENDATION'
                    : `ALTERNATIVE 0${recommendation.rank}`
                }}
              </div>

              <h3>SQUAD 0{{ recommendation.rank }}</h3>
            </div>

            <div class="score-display">
              <strong>
                {{ formatScore(recommendation.score) }}
              </strong>
              <span>FIT SCORE / 100</span>
            </div>

          </div>

          <div class="score-track">
            <div
              class="score-fill"
              :style="{ width: recommendation.score + '%' }"
            ></div>
          </div>

          <div class="allied-grid">

            <div
              v-for="(character, index) in recommendation.squad"
              :key="index"
              class="allied-card"
            >
              <div class="unit-label">
                ALLIED UNIT 0{{ index + 1 }}
              </div>

              <div class="character-display allied-display">
                <div class="character-symbol">
                  {{ symbols[character] }}
                </div>
              </div>

              <div class="character-name">
                {{ character }}
              </div>
            </div>

          </div>

          <div class="squad-information">
            <span>PLAYSTYLE: {{ result.playstyle }}</span>

            <span>
              UNIQUE CLASSES:
              {{ recommendation.unique_classes }}/4
            </span>
          </div>

          <div class="attribute-grid">

            <div
              v-for="attribute in attributes"
              :key="attribute.key"
              class="attribute-item"
            >
              <div class="attribute-heading">
                <span>{{ attribute.name }}</span>
                <strong>
                  {{ recommendation.profile[attribute.key] }}
                </strong>
              </div>

              <div class="attribute-track">
                <div
                  class="attribute-fill"
                  :style="{
                    width:
                      recommendation.profile[attribute.key] + '%'
                  }"
                ></div>
              </div>
            </div>

          </div>

        </article>

            <div class="model-notice">
            The NEXUS AI Engine has analyzed 495 possible squad
            compositions and identified the most promising lineups
            based on the enemy squad and your preferred playstyle.
            These recommendations are designed to give you
            a competitive advantage.
            </div>
      </template>

    </section>

    <div class="engine-footer">
      <span>NEXUS ML ENGINE</span>
      <span>RANDOM FOREST REGRESSOR</span>
      <span>SCIKIT-LEARN</span>
      <span>4 VS 4</span>
    </div>

  </main>
</template>

<style scoped>
.squad-page {
  --cyan: #00d9ff;
  --red: #ff3655;
  --muted: #8194a5;
  --border: #263b4b;
  width: 100%;
  max-width: 1500px;
  margin: 0 auto;
  padding: 40px 48px;
  box-sizing: border-box;
  color: #eaf5ff;
}

.page-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 30px;
  margin-bottom: 30px;
}

.eyebrow {
  color: var(--cyan);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 3px;
  margin-bottom: 12px;
}

.page-heading h1 {
  font-size: 44px;
  font-weight: 900;
  letter-spacing: 2px;
  margin: 0 0 12px;
}

.page-heading h1 span {
  color: var(--cyan);
}

.page-heading p {
  color: var(--muted);
  font-size: 14px;
  margin: 0;
}

.system-status {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 13px 18px;
  border: 1px solid #00d9ff40;
  background: #00d9ff08;
  color: var(--cyan);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 1px;
  white-space: nowrap;
}

.status-dot {
  width: 8px;
  height: 8px;
  background: var(--cyan);
  box-shadow: 0 0 12px var(--cyan);
}

.system-status.offline {
  color: var(--red);
  border-color: #ff365540;
  background: #ff365508;
}

.offline .status-dot {
  background: var(--red);
  box-shadow: 0 0 12px var(--red);
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.metric-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
  background: #0b141e;
  border: 1px solid var(--border);
  border-top: 2px solid var(--cyan);
  padding: 20px;
}

.metric-card span {
  font-size: 10px;
  color: var(--muted);
  font-weight: 800;
  letter-spacing: 1.5px;
}

.metric-card strong {
  color: var(--cyan);
  font-size: 32px;
  font-weight: 900;
}

.metric-card small {
  font-size: 11px;
  color: var(--muted);
}

.configuration-panel,
.results-panel {
  background: #0b141e;
  border: 1px solid var(--border);
  padding: 28px;
  margin-bottom: 24px;
}

.section-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.section-heading > div {
  display: flex;
  align-items: center;
  gap: 14px;
}

.section-number {
  color: var(--cyan);
  font-size: 14px;
  font-weight: 900;
  border: 1px solid #00d9ff50;
  background: #00d9ff08;
  padding: 8px 10px;
}

.section-number.red {
  color: var(--red);
  border-color: #ff365550;
  background: #ff365508;
}

.section-heading h2 {
  font-size: 18px;
  font-weight: 800;
  letter-spacing: 1.5px;
  margin: 0;
}

.section-description {
  color: var(--muted);
  font-size: 13px;
  margin: 14px 0 22px;
}

.enemy-grid,
.allied-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.enemy-card,
.allied-card {
  min-width: 0;
  padding: 16px;
  background: #101d29;
  border: 1px solid var(--border);
}

.enemy-card {
  border-color: #ff365535;
  background: #ff365505;
}

.unit-label {
  font-size: 10px;
  letter-spacing: 1.5px;
  font-weight: 800;
  color: var(--muted);
}

.character-display {
  height: 150px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 14px 0;
  position: relative;
  overflow: hidden;
}

.enemy-display {
  color: var(--red);
  background: radial-gradient(
    circle,
    #ff36551c,
    transparent 70%
  );
  border: 1px solid #ff365520;
}

.allied-display {
  color: var(--cyan);
  background: radial-gradient(
    circle,
    #00d9ff1c,
    transparent 70%
  );
  border: 1px solid #00d9ff20;
}

.character-symbol {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 86px;
  height: 86px;
  border: 1px solid currentColor;
  font-size: 30px;
  font-weight: 900;
  letter-spacing: 2px;
  clip-path: polygon(
    15% 0,
    100% 0,
    100% 85%,
    85% 100%,
    0 100%,
    0 15%
  );
  background: #ffffff05;
}

.character-name {
  font-size: 17px;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 12px;
  overflow-wrap: anywhere;
}

.enemy-card select {
  width: 100%;
  height: 42px;
  padding: 0 12px;
  background: #101923;
  color: #eaf5ff;
  border: 1px solid #ff365550;
  outline: none;
  font-family: inherit;
  font-size: 13px;
  cursor: pointer;
  box-sizing: border-box;
}

.enemy-card select:focus {
  border-color: var(--red);
}

.panel-divider {
  height: 1px;
  background: var(--border);
  margin: 28px 0;
}

.playstyle-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.playstyle-card {
  display: flex;
  align-items: center;
  gap: 14px;
  text-align: left;
  min-height: 92px;
  padding: 16px;
  border: 1px solid var(--border);
  background: #101d29;
  color: #eaf5ff;
  font-family: inherit;
  cursor: pointer;
  transition: 0.2s ease;
}

.playstyle-card:hover {
  border-color: #00d9ff80;
  background: #00d9ff08;
}

.playstyle-card.selected {
  border-color: var(--cyan);
  background: #00d9ff0d;
  box-shadow: inset 3px 0 0 var(--cyan);
}

.style-symbol {
  width: 46px;
  height: 46px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #ffffff04;
  border: 1px solid var(--border);
  color: var(--muted);
  font-size: 16px;
  font-weight: 900;
}

.selected .style-symbol {
  color: var(--cyan);
  border-color: #00d9ff60;
}

.style-content {
  display: flex;
  flex-direction: column;
  gap: 6px;
  flex: 1;
}

.style-content strong {
  font-size: 14px;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.selected .style-content strong {
  color: var(--cyan);
}

.style-content small {
  color: var(--muted);
  font-size: 11px;
  line-height: 1.5;
}

.selection-indicator {
  width: 10px;
  height: 10px;
  border: 1px solid var(--border);
  flex-shrink: 0;
}

.selected .selection-indicator {
  border-color: var(--cyan);
  background: var(--cyan);
  box-shadow: 0 0 10px #00d9ff70;
}

.action-row {
  display: flex;
  gap: 14px;
  margin-top: 26px;
}

.outline-button {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 12px 20px;
  background: transparent;
  border: 1px solid var(--border);
  color: var(--muted);
  font-family: inherit;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 1.5px;
  cursor: pointer;
  transition: 0.2s ease;
}

.outline-button:hover {
  border-color: var(--cyan);
  color: var(--cyan);
}

.red-button {
  color: var(--red);
  border-color: #ff365550;
}

.red-button:hover {
  color: var(--red);
  border-color: var(--red);
  background: #ff365510;
}

.reset-button {
  min-width: 160px;
  height: 58px;
}

.generate-button {
  flex: 1;
  height: 58px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  background: var(--cyan);
  color: #041018;
  border: 1px solid var(--cyan);
  font-family: inherit;
  font-size: 15px;
  font-weight: 900;
  letter-spacing: 2px;
  cursor: pointer;
  transition: 0.2s ease;
}

.generate-button:hover {
  background: #66eaff;
  box-shadow: 0 0 25px #00d9ff30;
}

button:disabled,
select:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.error-message {
  color: var(--red);
  border: 1px solid #ff365550;
  background: #ff365508;
  padding: 14px;
  font-size: 13px;
  margin-top: 16px;
}

.evaluation-label {
  color: var(--cyan);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 1px;
}

.empty-state {
  min-height: 280px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 30px;
}

.empty-symbol {
  width: 76px;
  height: 76px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--cyan);
  border: 1px solid #00d9ff40;
  background: #00d9ff08;
  font-size: 26px;
  font-weight: 900;
  margin-bottom: 18px;
}

.empty-state h3 {
  color: #eaf5ff;
  font-size: 16px;
  letter-spacing: 2px;
  margin: 0 0 10px;
}

.empty-state p {
  color: var(--muted);
  font-size: 13px;
  max-width: 480px;
  line-height: 1.7;
}

.recommendation-card {
  margin-top: 22px;
  padding: 24px;
  background: #101923;
  border: 1px solid var(--border);
}

.recommendation-card.best {
  border-color: #00d9ff80;
  background: #00d9ff04;
  box-shadow: inset 0 2px 0 var(--cyan);
}

.recommendation-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.rank-label {
  font-size: 10px;
  font-weight: 800;
  color: var(--muted);
  letter-spacing: 2px;
  margin-bottom: 8px;
}

.best .rank-label {
  color: var(--cyan);
}

.recommendation-heading h3 {
  font-size: 23px;
  font-weight: 900;
  letter-spacing: 2px;
  margin: 0;
}

.score-display {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
}

.score-display strong {
  color: var(--cyan);
  font-size: 34px;
  font-weight: 900;
}

.score-display span {
  color: var(--muted);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1px;
}

.score-track {
  height: 5px;
  background: #263b4b;
  margin: 18px 0 22px;
}

.score-fill {
  height: 100%;
  background: var(--cyan);
  box-shadow: 0 0 10px #00d9ff40;
}

.allied-card {
  border-color: #00d9ff30;
}

.allied-card .character-name {
  color: var(--cyan);
  margin-bottom: 0;
}

.squad-information {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  margin: 22px 0;
  color: var(--muted);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1px;
  text-transform: uppercase;
}

.attribute-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px 24px;
  padding-top: 20px;
  border-top: 1px solid var(--border);
}

.attribute-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 9px;
}

.attribute-heading span {
  color: var(--muted);
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
}

.attribute-heading strong {
  color: var(--cyan);
  font-size: 12px;
}

.attribute-track {
  height: 5px;
  background: #263b4b;
}

.attribute-fill {
  height: 100%;
  background: var(--cyan);
}

.model-notice {
  margin-top: 22px;
  padding: 14px 18px;
  border-left: 2px solid var(--cyan);
  background: #00d9ff06;
  color: var(--muted);
  font-size: 12px;
  line-height: 1.7;
}

.engine-footer {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  color: #607384;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1.5px;
  padding: 4px 0 20px;
}

.loader {
  width: 16px;
  height: 16px;
  border: 2px solid #04101840;
  border-top-color: #041018;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.loading-orbit {
  width: 60px;
  height: 60px;
  border: 2px solid #00d9ff20;
  border-top-color: var(--cyan);
  border-radius: 50%;
  margin-bottom: 24px;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
