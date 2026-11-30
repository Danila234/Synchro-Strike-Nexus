
import { createRouter, createWebHistory } from 'vue-router'

import HomeView from '../views/HomeView.vue'
import StoreView from '../views/StoreView.vue'
import AdvisorView from '../views/AdvisorView.vue'
import ProfileView from '../views/ProfileView.vue'
import LoginView from '../views/LoginView.vue'
import PaymentResultView from '../views/PaymentResultView.vue'

const router = createRouter({
  history: createWebHistory(),

  routes: [
    { path: '/', component: HomeView },
    { path: '/store', component: StoreView },
    { path: '/advisor', component: AdvisorView },
    { path: '/profile', component: ProfileView },
    { path: '/login', component: LoginView },
    { path: '/payment/result', component: PaymentResultView },
    { path: '/:pathMatch(.*)*', redirect: '/' }
  ]
})

export default router
