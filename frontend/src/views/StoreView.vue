
<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { apiRequest, token, logout } from '../api.js'

const router = useRouter()

const products = ref([])
const selectedItem = ref(null)
const loading = ref(true)
const processing = ref(false)
const error = ref('')

async function loadProducts() {
  loading.value = true

  try {
    products.value = await apiRequest('/products')
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

function selectProduct(product) {
  if (!token.value) {
    router.push('/login')
    return
  }

  error.value = ''
  selectedItem.value = product
}

function formatPrice(cents) {
  return `$${(cents / 100).toFixed(2)}`
}

async function checkout() {
  if (!selectedItem.value || processing.value) return

  processing.value = true
  error.value = ''

  let order = null

  try {
    order = await apiRequest(
      `/paypal/orders/${selectedItem.value.id}`,
      'POST'
    )

    const payment = await apiRequest(
      `/paypal/orders/${order.id}/checkout`,
      'POST'
    )

    if (payment.checkout_url) {
      window.location.assign(payment.checkout_url)
    } else {
      router.push({
        path: '/payment/result',
        query: {
          order_id: order.id
        }
      })
    }

  } catch (err) {
    error.value = err.message

    if (err.status === 401) {
      logout()
      router.push('/login')
    } else if (order) {
      router.push({
        path: '/payment/result',
        query: {
          order_id: order.id
        }
      })
    }

  } finally {
    processing.value = false
  }
}

onMounted(loadProducts)
</script>

<template>
  <main class="page">

    <p class="page-label">COSMETICS</p>
    <h1 class="page-title">Store</h1>

    <p class="store-description">
      Customize your Nexus experience.
    </p>

    <p v-if="loading">Loading products...</p>

    <div v-else class="product-grid">

      <article
        v-for="product in products"
        :key="product.id"
        class="product-card"
      >

        <div
          class="product-image"
          :style="{ '--item-color': product.color }"
        >
          <div class="product-shape">
            {{ product.symbol }}
          </div>
        </div>

        <div class="product-info">
          <p>{{ product.type }}</p>
          <h3>{{ product.name }}</h3>
        </div>

        <div class="product-bottom">

          <strong>
            {{ formatPrice(product.price_cents) }}
          </strong>

          <button
            class="primary-button"
            :disabled="processing"
            @click="selectProduct(product)"
          >
            Buy
          </button>

        </div>

      </article>

    </div>

    <section
      v-if="selectedItem"
      class="panel checkout-panel"
    >

      <p class="page-label">CHECKOUT</p>

      <h2>{{ selectedItem.name }}</h2>

      <div class="checkout-summary">
        <span>Total</span>
        <strong>
          {{ formatPrice(selectedItem.price_cents) }}
        </strong>
      </div>

      <div class="payment-notice">
        <strong>PayPal Sandbox</strong>
        <p>No real money will be charged.</p>
      </div>

      <div class="checkout-actions">

        <button
          class="paypal-button"
          :disabled="processing"
          @click="checkout"
        >
          {{
            processing
              ? 'Connecting to PayPal...'
              : 'Pay with PayPal'
          }}
        </button>

        <button
          class="secondary-button"
          :disabled="processing"
          @click="selectedItem = null"
        >
          Cancel
        </button>

      </div>

    </section>

    <p v-if="error" class="error-message">
      {{ error }}
    </p>

  </main>
</template>

<style scoped>
.store-description {
  color: #8792a3;
  margin-bottom: 30px;
}

.checkout-panel {
  max-width: 560px;
  margin: 35px auto;
  padding: 30px;
}

.checkout-summary {
  display: flex;
  justify-content: space-between;
  padding: 20px 0;
}

.checkout-actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-top: 20px;
}

.paypal-button {
  width: 100%;
  padding: 15px 24px;
  border: none;
  border-radius: 5px;
  background: #ffc439;
  color: #003087;
  font-size: 16px;
  font-weight: 700;
  cursor: pointer;
  transition: background .2s;
}

.paypal-button:hover {
  background: #ffb820;
}

.paypal-button:disabled {
  opacity: .5;
  cursor: wait;
}
</style>
