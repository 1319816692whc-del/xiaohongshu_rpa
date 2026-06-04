import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/login', name: 'Login', component: () => import('../views/Login.vue') },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', name: 'Dashboard', component: () => import('../views/Dashboard.vue') },
      { path: 'devices', name: 'Devices', component: () => import('../views/Devices.vue') },
      { path: 'conversations', name: 'Conversations', component: () => import('../views/Conversations.vue') },
      { path: 'conversations/:id', name: 'ChatView', component: () => import('../views/ChatView.vue') },
      { path: 'llm-providers', name: 'LLMProviders', component: () => import('../views/LLMProviders.vue') },
      { path: 'prompts', name: 'Prompts', component: () => import('../views/Prompts.vue') },
      { path: 'auto-reply', name: 'AutoReply', component: () => import('../views/AutoReply.vue') },
      { path: 'settings', name: 'Settings', component: () => import('../views/Settings.vue') },
    ],
  },
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to) => {
  const token = localStorage.getItem('token')
  if (to.name !== 'Login' && !token) return { name: 'Login' }
})

export default router
