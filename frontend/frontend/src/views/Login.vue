<template>
  <div class="d-flex justify-content-center align-items-center vh-100">
    <div class="card p-5" style="width: 400px;">
      <h3 class="text-center mb-4 fw-bold" style="color: #44476a;">Login</h3>
      


      <form @submit.prevent="handleLogin">
        <div class="mb-4">
          <label class="form-label ms-2 text-muted">Username</label>
          <input 
            type="text" 
            class="form-control" 
            v-model="username" 
            required 
            placeholder="Enter username"
          >
        </div>
        
        <div class="mb-4">
          <label class="form-label ms-2 text-muted">Password</label>
          <input 
            type="password" 
            class="form-control" 
            v-model="password" 
            required 
            placeholder="Enter password"
          >
        </div>

        <div class="d-grid gap-3">
          <button type="submit" class="btn btn-neumorphic text-primary" :disabled="loading">
            <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
            Login
          </button>
          
          <router-link to="/register" class="btn btn-neumorphic text-secondary text-decoration-none text-center">
            Register
          </router-link>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore, useToastStore } from '../store'
import axios from 'axios'

const router = useRouter()
const authStore = useAuthStore()
const toastStore = useToastStore()

const username = ref('')
const password = ref('')
const loading = ref(false)

const handleLogin = async () => {
  loading.value = true
  
  try {
    const response = await axios.post('/api/login', {
      username: username.value,
      password: password.value
    })
    
    const { access_token, role } = response.data
    authStore.login(access_token, role)
    
    if (role === 'admin') {
      router.push('/admin/dashboard')
    } else {
      router.push('/user/dashboard')
    }
  } catch (err) {
    const msg = err.response?.data?.msg || 'Login failed'
    if (!err.response) {
       toastStore.add({ message: 'Network error. Is the backend running?', type: 'error' })
    } else {
       toastStore.add({ message: msg, type: 'error' })
    }
  } finally {
    loading.value = false
  }
}
</script>