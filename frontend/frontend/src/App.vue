<template>
  <AdminNavbar v-if="authStore.isAuthenticated && authStore.role === 'admin'" />
  <UserNavbar v-if="authStore.isAuthenticated && authStore.role === 'user'" />
  <div class="container mt-4">
    <RouterView />
  </div>
  <ToastContainer />
  <ConfirmationDialog />
</template>

<script setup>
import AdminNavbar from './components/AdminNavbar.vue'
import UserNavbar from './components/UserNavbar.vue'
import ToastContainer from './components/ToastContainer.vue'
import ConfirmationDialog from './components/ConfirmationDialog.vue'
import { RouterView } from 'vue-router'
import { useAuthStore } from './store'

const authStore = useAuthStore()
</script>
