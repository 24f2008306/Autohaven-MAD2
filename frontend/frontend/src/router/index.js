import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../store' // Import the store to check auth status
import AdminUsers from '../views/AdminUsers.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('../views/Login.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/register',
      name: 'register',
      component: () => import('../views/Register.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/admin/dashboard',
      name: 'admin-dashboard',
      component: () => import('../views/AdminDashboard.vue'),
      meta: { requiresAuth: true, role: 'admin' } // Explicitly require 'admin' role
    },
    {
      path: '/admin/users',
      name: 'admin-users',
      component: AdminUsers,
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/summary',
      name: 'admin-summary',
      component: () => import('../views/AdminSummary.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/user/dashboard',
      name: 'user-dashboard',
      component: () => import('../views/UserDashboard.vue'),
      meta: { requiresAuth: true, role: 'user' } // Explicitly require 'user' role
    },
    {
      path: '/user/summary',
      name: 'user-summary',
      component: () => import('../views/UserSummary.vue'),
      meta: { requiresAuth: true, role: 'user' }
    }
  ]
})

// Navigation Guard
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  const isAuthenticated = authStore.isAuthenticated
  const userRole = authStore.role

  // 1. Check if the route requires authentication
  if (to.meta.requiresAuth && !isAuthenticated) {
    // If not logged in, redirect to login page
    return next({ name: 'home' })
  }

  // 2. Check for role-based access
  if (to.meta.role) {
    if (to.meta.role !== userRole) {
      // If logged in but wrong role, redirect to their appropriate dashboard
      if (userRole === 'admin') {
         return next({ name: 'admin-dashboard' })
      } else if (userRole === 'user') {
         return next({ name: 'user-dashboard' })
      } else {
         // Fallback
         return next({ name: 'home' })
      }
    }
  }

  // 3. If logged in and trying to access Login/Register, redirect to dashboard
  if ((to.name === 'home' || to.name === 'register') && isAuthenticated) {
    if (userRole === 'admin') {
       return next({ name: 'admin-dashboard' })
    } else {
       return next({ name: 'user-dashboard' })
    }
  }

  next() // Proceed as normal
})

export default router