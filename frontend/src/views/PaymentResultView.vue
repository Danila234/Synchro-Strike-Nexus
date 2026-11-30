
<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import { apiRequest } from '../api.js'

const route = useRoute()

const order = ref(null)
const loading = ref(true)
const processing = ref(false)
const error = ref('')
const paymentError = ref('')

async function loadOrder() {
  loading.value = true
  error.value = ''
  paymentError.value = ''

  try {
    const id = Number(route.query.order_id)

    if (!Number.isInteger(id) || id <= 0) {
      throw new Error('Invalid order ID')
    }

    order.value = await apiRequest(
      `/paypal/orders/${id}`
    )

    if (
      order.value.status === 'pending' &&
      order.value.paypal_order_id &&
      route.query.cancelled !== '1'
    ) {
      try {
        await apiRequest(
          `/paypal/orders/${id}/verify`,
          'POST'
        )

        order.value = await apiRequest(
          `/paypal/orders/${id}`
        )

      } catch (err) {
        paymentError.value = err.message
      }
    }

  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

async function continuePayment() {
  if (!order.value || processing.value) return

  processing.value = true
  paymentError.value = ''

  try {
    const payment = await apiRequest(
      `/paypal/orders/${order.value.id}/checkout`,
      'POST'
    )

    if (payment.checkout_url) {
      window.location.assign(payment.checkout_url)
    } else {
      await apiRequest(
        `/paypal/orders/${order.value.id}/verify`,
        'POST'
      )

      order.value = await apiRequest(
        `/paypal/orders/${order.value.id}`
      )
    }

  } catch (err) {
    paymentError.value = err.message
  } finally {
    processing.value = false
  }
}

async function copyKey() {
  if (!order.value?.activation_key) return

  try {
    await navigator.clipboard.writeText(
      order.value.activation_key
    )
  } catch {
    paymentError.value = 'Unable to copy key'
  }
}

onMounted(loadOrder)
</script>

<template>
  <main class="page">

    <p class="page-label">PAYMENT RESULT</p>

    <section class="panel payment-result">

      <h2 v-if="loading">
        Checking payment...
      </h2>

      <template v-else-if="error">
        <h2 class="failed">Order unavailable</h2>
        <p>{{ error }}</p>
      </template>

      <template v-else-if="order">

        <div
          v-if="order.status === 'completed'"
          class="success-icon"
        >
          ✓
        </div>

        <h2 :class="order.status">
          {{
            order.status === 'completed'
              ? 'Payment Successful'
              : order.status === 'pending'
                ? 'Awaiting Payment'
                : 'Order Cancelled'
          }}
        </h2>

        <h3>{{ order.product_name }}</h3>

        <p>Order #{{ order.id }}</p>

        <p class="order-price">
          ${{ (order.price_cents / 100).toFixed(2) }}
        </p>

        <p class="sandbox-label">
          PAYPAL SANDBOX
        </p>

        <template v-if="order.status === 'completed'">

          <p>Your activation key</p>

          <div class="activation-key">
            {{ order.activation_key }}
          </div>

          <button
            class="secondary-button"
            @click="copyKey"
          >
            Copy Key
          </button>

          <p class="result-note">
            Your purchase is saved in your profile.
          </p>

        </template>

        <template v-if="order.status === 'pending'">

          <p v-if="route.query.cancelled === '1'">
            Checkout was cancelled. You can continue
            your payment.
          </p>

          <button
            class="paypal-button"
            :disabled="processing"
            @click="continuePayment"
          >
            {{
              processing
                ? 'Processing...'
                : 'Continue with PayPal'
            }}
          </button>

          <button
            class="secondary-button"
            :disabled="processing"
            @click="loadOrder"
          >
            Refresh Status
          </button>

        </template>

        <p v-if="paymentError" class="payment-error">
          {{ paymentError }}
        </p>

      </template>

      <div class="result-actions">

        <RouterLink
          to="/profile"
          class="primary-button"
        >
          Go to Profile
        </RouterLink>

        <RouterLink
          to="/store"
          class="secondary-button"
        >
          Back to Store
        </RouterLink>

      </div>

    </section>

  </main>
</template>

<style scoped>
.payment-result {
  max-width: 600px;
  margin: 40px auto;
  padding: 40px;
  text-align: center;
}

.payment-result h2 {
  font-size: 28px;
  margin-bottom: 20px;
}

.success-icon {
  width: 70px;
  height: 70px;
  display: grid;
  place-items: center;
  margin: 0 auto 25px;
  border: 1px solid #00d9ff;
  border-radius: 50%;
  color: #00d9ff;
  font-size: 34px;
  background: rgba(0, 217, 255, .08);
}

.completed {
  color: #00d9ff;
}

.pending {
  color: #ffb020;
}

.cancelled,
.failed {
  color: #ff3655;
}

.order-price {
  font-size: 24px;
  font-weight: 700;
  margin: 15px 0;
}

.sandbox-label {
  font-size: 11px;
  letter-spacing: 2px;
  color: #8792a3;
  margin: 20px 0;
}

.activation-key {
  margin: 25px 0;
  padding: 18px;
  border: 1px solid #00d9ff;
  background: rgba(0, 217, 255, .05);
  color: #00d9ff;
  font-family: monospace;
  letter-spacing: 2px;
  overflow-wrap: anywhere;
}

.result-note {
  margin: 20px 0;
  color: #8792a3;
  font-size: 13px;
}

.payment-error {
  color: #ffb020;
  font-size: 13px;
  margin: 20px 0;
}

.paypal-button {
  display: block;
  width: 100%;
  margin: 20px 0 12px;
  padding: 15px;
  border: none;
  border-radius: 5px;
  background: #ffc439;
  color: #003087;
  font-weight: 700;
  cursor: pointer;
}

.paypal-button:disabled {
  opacity: .5;
}

.result-actions {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 15px;
  margin-top: 30px;
}
</style>
