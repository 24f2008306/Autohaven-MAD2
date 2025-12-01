<template>
  <nav class="navbar navbar-expand-lg navbar-neumorphic">
    <div class="container-fluid">
      <a class="navbar-brand fw-bold" href="#">
        <i class="bi bi-car-front-fill me-2"></i>AutoHaven <span class="badge bg-danger ms-2" style="font-size: 0.7em;">Admin</span>
      </a>
      <button class="navbar-toggler shadow-soft" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
        <span class="navbar-toggler-icon"></span>
      </button>
      <div class="collapse navbar-collapse" id="navbarNav">
        <ul class="navbar-nav ms-auto gap-3 align-items-center">
          <li class="nav-item">
            <router-link to="/admin/dashboard" class="nav-link" active-class="active">
              Dashboard
            </router-link>
          </li>
          <li class="nav-item">
            <router-link to="/admin/users" class="nav-link" active-class="active">
              Users
            </router-link>
          </li>
          <li class="nav-item">
            <router-link to="/admin/summary" class="nav-link" active-class="active">
              Summary
            </router-link>
          </li>
          <li class="nav-item">
            <button class="btn btn-neumorphic btn-sm text-danger" @click.prevent="logout">
              Logout
            </button>
          </li>
        </ul>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { useAuthStore } from '../store'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()

const logout = () => {
  authStore.logout()
  router.push('/')
}
</script>

<style scoped>
.navbar-neumorphic {
  background-color: var(--primary);
  box-shadow: 5px 5px 10px #b8b9be, -5px -5px 10px #ffffff;
  padding: 1rem 2rem;
  border-radius: 0 0 1rem 1rem;
  margin-bottom: 2rem;
}

.navbar-brand {
  color: #44476a;
  font-size: 1.5rem;
}

.nav-link {
  color: #44476a;
  font-weight: 600;
  padding: 0.5rem 1rem;
  border-radius: 0.5rem;
  transition: all 0.2s ease;
}

.nav-link:hover {
  color: var(--primary-text);
  background-color: rgba(255, 255, 255, 0.5);
}

.nav-link.active {
  color: var(--primary-text);
  box-shadow: inset 2px 2px 5px #b8b9be, inset -3px -3px 7px #ffffff;
}

.btn-neumorphic {
  border: none;
  border-radius: 0.5rem;
  background: var(--primary);
  box-shadow: 3px 3px 6px #b8b9be, -3px -3px 6px #ffffff;
  font-weight: 600;
  transition: all 0.2s ease;
}

.btn-neumorphic:hover {
  box-shadow: inset 2px 2px 5px #b8b9be, inset -3px -3px 7px #ffffff;
  transform: translateY(1px);
}

.btn-neumorphic:active {
  box-shadow: inset 2px 2px 5px #b8b9be, inset -3px -3px 7px #ffffff;
  transform: translateY(1px);
}
</style>
