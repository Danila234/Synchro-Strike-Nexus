<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { apiRequest, token, logout } from '../api'

const router = useRouter()

const user = ref(null)
const purchases = ref([])
const orders = ref([])

const loading = ref(true)
const error = ref('')
const orderError = ref('')

const selectedOrder = ref(null)
const deleting = ref(false)
const copiedKey = ref('')

async function loadProfile() {
  if (!token.value) {
    router.push('/login')
    return
  }

  loading.value = true
  error.value = ''

  try {
    const profile = await apiRequest('/profile')

    user.value = profile.user
    purchases.value = profile.purchases || []

    await loadOrders()

  } catch (err) {
    error.value = err.message

    if (err.status === 401) {
      logout()
      router.push('/login')
    }

  } finally {
    loading.value = false
  }
}

async function loadOrders() {
  try {
    const response = await apiRequest('/paypal/orders')

    orders.value = Array.isArray(response)
      ? response
      : response.orders || []

  } catch (err) {
    orderError.value = err.message
  }
}

function openDelete(order) {
  orderError.value = ''
  selectedOrder.value = order
}

function closeDelete() {
  if (deleting.value) return

  selectedOrder.value = null
}

async function confirmDelete() {
  if (!selectedOrder.value || deleting.value) return

  const orderId = selectedOrder.value.id

  deleting.value = true
  orderError.value = ''

  try {
    await apiRequest(
      `/paypal/orders/${orderId}`,
      'DELETE'
    )

    orders.value = orders.value.filter(
      order => order.id !== orderId
    )

    selectedOrder.value = null

  } catch (err) {
    orderError.value = err.message

  } finally {
    deleting.value = false
  }
}

function formatPrice(cents) {
  return `$${(Number(cents) / 100).toFixed(2)}`
}

function formatDate(value) {
  if (!value) return '—'

  const date = new Date(value)

  if (Number.isNaN(date.getTime())) {
    return value
  }

  return date.toLocaleDateString('en-GB', {
    day: '2-digit',
    month: 'short',
    year: 'numeric'
  })
}

async function copyKey(key) {
  try {
    await navigator.clipboard.writeText(key)

    copiedKey.value = key

    setTimeout(() => {
      if (copiedKey.value === key) {
        copiedKey.value = ''
      }
    }, 1800)

  } catch {
    error.value = 'Unable to copy activation key'
  }
}

onMounted(loadProfile)
</script>

<template>
  <main class="nexus-profile-page">

    <div class="nexus-page-heading">

      <div class="nexus-eyebrow">
        PLAYER ACCOUNT / NEXUS NETWORK
      </div>

      <h1>Profile</h1>

      <p>
        Manage your account, cosmetics and orders.
      </p>

    </div>

    <div v-if="loading" class="nexus-loading">
      LOADING PLAYER DATA...
    </div>

    <div v-if="error" class="nexus-error">
      {{ error }}
    </div>

    <template v-if="user && !loading">

      <div class="nexus-profile-grid">

        <!-- ACCOUNT -->

        <section class="nexus-panel account-panel">

          <div class="nexus-panel-label">
            01 / PLAYER IDENTITY
          </div>

          <div class="nexus-profile-avatar">
            {{ user.username.charAt(0).toUpperCase() }}
          </div>

          <h2>{{ user.username }}</h2>

          <div class="nexus-player-status">
            <span></span>
            REGISTERED PLAYER
          </div>

          <div class="nexus-account-data">

            <div class="nexus-data-row">
              <span>Username</span>
              <strong>{{ user.username }}</strong>
            </div>

            <div class="nexus-data-row">
              <span>Email</span>
              <strong>{{ user.email }}</strong>
            </div>

            <div class="nexus-data-row">
              <span>Player ID</span>
              <strong>#{{ user.id }}</strong>
            </div>

            <div class="nexus-data-row">
              <span>Member since</span>
              <strong>
                {{ formatDate(user.created_at) }}
              </strong>
            </div>

          </div>

        </section>

        <!-- PURCHASED KEYS -->

        <section class="nexus-panel inventory-panel">

          <div class="nexus-panel-label">
            02 / PLAYER INVENTORY
          </div>

          <div class="nexus-section-heading">

            <h2>Purchased Keys</h2>

            <span class="nexus-counter">
              {{ purchases.length }} ITEMS
            </span>

          </div>

          <div
            v-if="purchases.length === 0"
            class="nexus-empty"
          >

            <div class="nexus-empty-icon">◇</div>

            <h3>Your inventory is empty</h3>

            <p>
              Purchased cosmetic activation keys
              will appear here.
            </p>

            <RouterLink
              to="/store"
              class="nexus-primary-button"
            >
              Explore Store ↗
            </RouterLink>

          </div>

          <div v-else class="nexus-inventory-list">

            <article
              v-for="purchase in purchases"
              :key="purchase.id || purchase.activation_key"
              class="nexus-inventory-item"
            >

              <div class="nexus-item-symbol">
                {{ purchase.product_name.charAt(0) }}
              </div>

              <div class="nexus-item-details">

                <div class="nexus-item-title">

                  <h3>{{ purchase.product_name }}</h3>

                  <span>
                    {{ formatPrice(purchase.price_cents) }}
                  </span>

                </div>

                <div class="nexus-key-label">
                  ACTIVATION KEY
                </div>

                <div class="nexus-key-row">

                  <code>
                    {{ purchase.activation_key }}
                  </code>

                  <button
                    class="nexus-copy-button"
                    @click="copyKey(purchase.activation_key)"
                  >
                    {{
                      copiedKey === purchase.activation_key
                        ? 'COPIED'
                        : 'COPY'
                    }}
                  </button>

                </div>

              </div>

            </article>

          </div>

        </section>

      </div>

      <!-- ORDER HISTORY -->

      <section class="nexus-panel nexus-order-panel">

        <div class="nexus-panel-label">
          03 / TRANSACTION ARCHIVE
        </div>

        <div class="nexus-section-heading">

          <h2>Order History</h2>

          <span class="nexus-counter">
            {{ orders.length }} ORDERS
          </span>

        </div>

        <div v-if="orderError" class="nexus-error">
          {{ orderError }}
        </div>

        <div
          v-if="orders.length === 0"
          class="nexus-empty"
        >

          <div class="nexus-empty-icon">▤</div>

          <h3>No orders found</h3>

          <p>Your order history will appear here.</p>

        </div>

        <div v-else class="nexus-order-table">

          <div class="nexus-order-table-header">
            <span>ORDER</span>
            <span>PRODUCT</span>
            <span>PRICE</span>
            <span>DATE</span>
            <span>STATUS</span>
            <span>ACTIONS</span>
          </div>

          <div
            v-for="order in orders"
            :key="order.id"
            class="nexus-order-row"
          >

            <span class="nexus-order-id">
              #{{ order.id }}
            </span>

            <strong>{{ order.product_name }}</strong>

            <span>
              {{ formatPrice(order.price_cents) }}
            </span>

            <span class="nexus-order-date">
              {{ formatDate(order.created_at) }}
            </span>

            <span
              class="nexus-order-status"
              :class="order.status"
            >
              {{ order.status }}
            </span>

            <div class="nexus-order-actions">

              <RouterLink
                :to="{
                  path: '/payment/result',
                  query: { order_id: order.id }
                }"
                class="nexus-details-button"
              >
                Details
              </RouterLink>

              <button
                class="nexus-delete-button"
                @click="openDelete(order)"
              >
                Delete
              </button>

            </div>

          </div>

        </div>

      </section>

    </template>

    <!-- DELETE CONFIRMATION -->

    <Teleport to="body">

      <div
        v-if="selectedOrder"
        class="nexus-modal-overlay"
        @click.self="closeDelete"
      >

        <section
          class="nexus-delete-modal"
          role="dialog"
          aria-modal="true"
          aria-labelledby="delete-title"
        >

          <div class="nexus-modal-icon">!</div>

          <div class="nexus-modal-label">
            CONFIRM ACTION
          </div>

          <h2 id="delete-title">
            Delete Order?
          </h2>

          <p>
            Are you sure you want to remove this
            order from your history?
          </p>

          <div class="nexus-modal-order">

            <span>
              ORDER #{{ selectedOrder.id }}
            </span>

            <strong>
              {{ selectedOrder.product_name }}
            </strong>

            <span>
              {{ formatPrice(selectedOrder.price_cents) }}
            </span>

          </div>

          <p class="nexus-modal-note">
            Removing an order from history does not
            refund the payment.
          </p>

          <div v-if="orderError" class="nexus-error">
            {{ orderError }}
          </div>

          <div class="nexus-modal-actions">

            <button
              class="nexus-modal-cancel"
              :disabled="deleting"
              @click="closeDelete"
            >
              Cancel
            </button>

            <button
              class="nexus-modal-confirm"
              :disabled="deleting"
              @click="confirmDelete"
            >
              {{ deleting ? 'Deleting...' : 'Delete Order' }}
            </button>

          </div>

        </section>

      </div>

    </Teleport>

  </main>
</template>

<style scoped>
.nexus-profile-page {
  width: 100%;
  max-width: 1600px;
  margin: 0 auto;
  padding: 32px 48px 50px;
  box-sizing: border-box;
  color: #edf5ff;
}

.nexus-page-heading {
  margin-bottom: 28px;
}

.nexus-eyebrow,
.nexus-panel-label {
  color: #00d9ff;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 2.5px;
}

.nexus-page-heading h1 {
  font-size: 44px;
  margin: 8px 0;
}

.nexus-page-heading p {
  color: #8598ad;
  font-size: 14px;
  margin: 0;
}

.nexus-profile-grid {
  display: grid;
  grid-template-columns: 340px minmax(0, 1fr);
  gap: 24px;
  margin-bottom: 24px;
}

.nexus-panel {
  position: relative;
  padding: 26px;
  background: linear-gradient(
    145deg,
    #0e1b29,
    #080e18 65%
  );
  border: 1px solid #24394d;
  box-shadow: 0 0 25px #00d9ff05;
  box-sizing: border-box;
}

.nexus-panel::before {
  content: '';
  position: absolute;
  top: -1px;
  left: -1px;
  width: 40px;
  height: 3px;
  background: #00d9ff;
  box-shadow: 0 0 12px #00d9ff60;
}

.nexus-panel h2 {
  font-size: 25px;
  margin: 15px 0;
}

.nexus-profile-avatar {
  width: 100px;
  height: 100px;
  margin: 32px auto 20px;
  display: grid;
  place-items: center;
  background: #00d9ff0c;
  color: #00d9ff;
  font-size: 48px;
  font-weight: 800;
  border: 1px solid #00d9ff80;
  clip-path: polygon(
    15% 0,
    85% 0,
    100% 15%,
    100% 85%,
    85% 100%,
    15% 100%,
    0 85%,
    0 15%
  );
}

.account-panel h2 {
  text-align: center;
  overflow-wrap: anywhere;
}

.nexus-player-status {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: #00d9ff;
  font-size: 10px;
  letter-spacing: 2px;
}

.nexus-player-status span {
  width: 6px;
  height: 6px;
  background: #00d9ff;
  border-radius: 50%;
  box-shadow: 0 0 10px #00d9ff;
}

.nexus-account-data {
  margin-top: 30px;
}

.nexus-data-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding: 15px 0;
  border-bottom: 1px solid #1c2d40;
  font-size: 12px;
}

.nexus-data-row span {
  color: #8296ac;
  flex-shrink: 0;
}

.nexus-data-row strong {
  color: #dce9f5;
  text-align: right;
  overflow-wrap: anywhere;
}

.nexus-section-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  margin-bottom: 18px;
}

.nexus-counter {
  color: #00d9ff;
  border: 1px solid #00d9ff35;
  padding: 6px 10px;
  font-size: 10px;
  letter-spacing: 1.5px;
  white-space: nowrap;
}

.nexus-empty {
  min-height: 240px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  text-align: center;
}

.nexus-empty-icon {
  color: #00d9ff;
  font-size: 50px;
  text-shadow: 0 0 20px #00d9ff40;
}

.nexus-empty h3 {
  font-size: 19px;
  margin: 12px 0 4px;
}

.nexus-empty p {
  color: #8296ac;
  font-size: 13px;
  margin: 8px 0 22px;
}

.nexus-primary-button {
  display: inline-block;
  padding: 12px 22px;
  background: #00d9ff;
  color: #041018;
  text-decoration: none;
  font-weight: 800;
  font-size: 12px;
}

.nexus-inventory-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.nexus-inventory-item {
  display: flex;
  align-items: center;
  gap: 18px;
  padding: 18px;
  border: 1px solid #263c50;
  background: #0b1521;
}

.nexus-item-symbol {
  width: 64px;
  height: 64px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  color: #00d9ff;
  background: #00d9ff0c;
  border: 1px solid #00d9ff40;
  font-size: 28px;
  font-weight: 800;
}

.nexus-item-details {
  flex: 1;
  min-width: 0;
}

.nexus-item-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}

.nexus-item-title h3 {
  font-size: 16px;
  margin: 0;
}

.nexus-item-title span {
  color: #00d9ff;
  font-weight: 700;
}

.nexus-key-label {
  font-size: 9px;
  color: #7e94aa;
  letter-spacing: 2px;
  margin-bottom: 7px;
}

.nexus-key-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.nexus-key-row code {
  flex: 1;
  min-width: 0;
  color: #00d9ff;
  background: #050b13;
  border: 1px solid #21394b;
  padding: 10px;
  font-size: 12px;
  overflow-wrap: anywhere;
}

.nexus-copy-button {
  padding: 10px 14px;
  background: #00d9ff0a;
  color: #00d9ff;
  border: 1px solid #00d9ff50;
  cursor: pointer;
  font-size: 11px;
}

.nexus-copy-button:hover {
  background: #00d9ff20;
}

/* ORDER HISTORY */

.nexus-order-table {
  width: 100%;
  overflow-x: auto;
}

.nexus-order-table-header,
.nexus-order-row {
  display: grid;
  grid-template-columns:
    0.6fr
    1.6fr
    0.7fr
    1fr
    1fr
    1.5fr;
  align-items: center;
  gap: 16px;
  min-width: 800px;
}

.nexus-order-table-header {
  padding: 15px 18px;
  color: #73899f;
  background: #060d16;
  font-size: 10px;
  letter-spacing: 1.5px;
}

.nexus-order-row {
  padding: 18px;
  font-size: 13px;
  border-bottom: 1px solid #203346;
  background: #0b1420;
  transition: 0.2s;
}

.nexus-order-row:hover {
  background: #101f2d;
}

.nexus-order-id {
  color: #00d9ff;
  font-family: monospace;
}

.nexus-order-date {
  color: #8ca0b5;
}

.nexus-order-status {
  width: fit-content;
  padding: 6px 10px;
  text-transform: uppercase;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 1px;
  color: #a4b3c4;
  border: 1px solid #35465a;
}

.nexus-order-status.completed {
  color: #00e8a0;
  background: #00e8a00a;
  border-color: #00e8a045;
}

.nexus-order-status.pending {
  color: #ffc45c;
  background: #ffc45c0a;
  border-color: #ffc45c45;
}

.nexus-order-status.cancelled {
  color: #ff3655;
  background: #ff36550a;
  border-color: #ff365545;
}

.nexus-order-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.nexus-details-button,
.nexus-delete-button {
  padding: 8px 12px;
  font-size: 11px;
  text-decoration: none;
  cursor: pointer;
  transition: 0.2s;
}

.nexus-details-button {
  color: #00d9ff;
  border: 1px solid #00d9ff45;
  background: #00d9ff08;
}

.nexus-details-button:hover {
  border-color: #00d9ff;
  background: #00d9ff15;
}

.nexus-delete-button {
  color: #ff3655;
  border: 1px solid #ff365545;
  background: #ff365508;
}

.nexus-delete-button:hover {
  border-color: #ff3655;
  background: #ff365515;
}

.nexus-error {
  color: #ff3655;
  padding: 12px 16px;
  border: 1px solid #ff365540;
  background: #ff36550a;
  font-size: 13px;
  margin-bottom: 16px;
}

.nexus-loading {
  color: #00d9ff;
  padding: 50px;
  text-align: center;
  letter-spacing: 3px;
}

/* CONFIRMATION MODAL */

.nexus-modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 99999;
  background: #02050bd9;
  backdrop-filter: blur(7px);
  display: flex;
  align-items: center;
  justify-content: center;
}

.nexus-delete-modal {
  width: 440px;
  padding: 32px;
  color: #edf5ff;
  background: linear-gradient(
    145deg,
    #1c1420,
    #0b111b
  );
  border: 1px solid #ff365570;
  box-shadow: 0 0 60px #ff365515;
  text-align: center;
  box-sizing: border-box;
}

.nexus-modal-icon {
  width: 54px;
  height: 54px;
  display: grid;
  place-items: center;
  margin: 0 auto 20px;
  color: #ff3655;
  border: 1px solid #ff3655;
  background: #ff365510;
  font-size: 30px;
  font-weight: 800;
}

.nexus-modal-label {
  color: #ff3655;
  font-size: 10px;
  letter-spacing: 3px;
}

.nexus-delete-modal h2 {
  font-size: 28px;
  margin: 12px 0;
}

.nexus-delete-modal p {
  color: #96a5b7;
  font-size: 14px;
  line-height: 1.6;
}

.nexus-modal-order {
  display: flex;
  flex-direction: column;
  gap: 9px;
  padding: 18px;
  margin: 22px 0;
  border: 1px solid #343244;
  background: #080d16;
}

.nexus-modal-order span {
  color: #8495a9;
  font-size: 12px;
}

.nexus-modal-order strong {
  color: #edf5ff;
  font-size: 18px;
}

.nexus-delete-modal .nexus-modal-note {
  font-size: 11px;
  color: #75879a;
}

.nexus-modal-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-top: 24px;
}

.nexus-modal-actions button {
  padding: 13px 16px;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
  transition: 0.2s;
}

.nexus-modal-cancel {
  color: #c7d5e5;
  background: #131e2c;
  border: 1px solid #35475b;
}

.nexus-modal-confirm {
  color: #fff;
  background: #ff3655;
  border: 1px solid #ff3655;
}

.nexus-modal-confirm:hover {
  box-shadow: 0 0 20px #ff365540;
}

.nexus-modal-actions button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>