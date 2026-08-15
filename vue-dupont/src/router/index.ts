import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'dashboard', component: () => import('@/pages/DashboardPage.vue') },
    { path: '/analysis', name: 'analysis', component: () => import('@/pages/AnalysisPage.vue') },
    { path: '/compare', name: 'compare', component: () => import('@/pages/ComparePage.vue') }
  ]
})

router.beforeEach((to, _from, next) => {
  next()
})

export default router