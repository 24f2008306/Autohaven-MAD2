<template>
  <div class="d-flex justify-content-center align-items-center vh-100">
    <div class="card p-5" style="width: 400px;">
      <h3 class="text-center mb-4 fw-bold" style="color: #44476a;">Register</h3>
      


      <form @submit.prevent="handleRegister">
        <div class="mb-3">
          <label class="form-label ms-2 text-muted">Username</label>
          <input type="text" class="form-control" v-model="username" required placeholder="Choose a username">
        </div>

        <div class="mb-3">
          <label class="form-label ms-2 text-muted">Email</label>
          <input type="email" class="form-control" v-model="email" required placeholder="Enter your email">
        </div>
        
        <div class="mb-3">
          <label class="form-label ms-2 text-muted">Password</label>
          <input type="password" class="form-control" v-model="password" required placeholder="Choose a password">
        </div>
        
        <div class="mb-4">
          <label class="form-label ms-2 text-muted">Vehicle Number</label>
          <input type="text" class="form-control" v-model="vehicleNumber" required placeholder="e.g. DL-01-AB-1234">
        </div>

        <div class="d-grid gap-3">
          <button type="submit" class="btn btn-neumorphic text-primary" :disabled="loading">
            <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
            Register
          </button>
          
          <router-link to="/" class="btn btn-neumorphic text-secondary text-decoration-none text-center">
            Back to Login
          </router-link>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'
import { useToastStore } from '../store'

const toastStore = useToastStore()

const username = ref('')
const email = ref('')
const password = ref('')
const vehicleNumber = ref('')
const loading = ref(false)

const handleRegister = async () => {
  loading.value = true
  
  try {
    await axios.post('/api/register', {
      username: username.value,
      email: email.value,
      password: password.value,
      vehicle_number: vehicleNumber.value
    })
    toastStore.add({ message: 'Registration successful! You can now login.', type: 'success' })
    // Clear form
    username.value = ''
    email.value = ''
    password.value = ''
    vehicleNumber.value = ''
  } catch (err) {
    const msg = err.response?.data?.msg || 'Registration failed'
    if (!err.response) {
       toastStore.add({ message: 'Network error.', type: 'error' })
    } else {
       toastStore.add({ message: msg, type: 'error' })
    }
  } finally {
    loading.value = false
  }
}
</script>