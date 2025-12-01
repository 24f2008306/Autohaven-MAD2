<template>
  <div class="container py-4">
    <div class="row mb-4">
      <div class="col-12">
        <h2 class="fw-bold text-dark">Registered Users</h2>
      </div>
    </div>

    <!-- Search Bar -->
    <div class="row mb-4">
      <div class="col-md-6">
        <div class="input-group">
          <input 
            type="text" 
            class="form-control shadow-inset" 
            placeholder="Search by username or user ID" 
            v-model="searchQuery"
          >
          <button class="btn btn-primary ms-2" @click="fetchUsers">Search</button>
        </div>
      </div>
    </div>

    <!-- Users Table -->
    <div class="card p-4 shadow-soft border-0">
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead>
            <tr>
              <th scope="col" class="text-muted border-0">User ID</th>
              <th scope="col" class="text-muted border-0">Username</th>
              <th scope="col" class="text-muted border-0">Vehicle Number</th>
              <th scope="col" class="text-muted border-0">Currently Parked</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in filteredUsers" :key="user.id">
              <td class="fw-bold text-secondary border-0">{{ user.id }}</td>
              <td class="border-0">{{ user.username }}</td>
              <td class="border-0">{{ user.vehicle_number }}</td>
              <td class="border-0">
                <span v-if="user.current_parked_lot" class="text-success fw-bold">
                   {{ user.current_parked_lot }}
                </span>
                <span v-else class="text-muted">-</span>
              </td>
            </tr>
            <tr v-if="filteredUsers.length === 0">
              <td colspan="4" class="text-center text-muted py-4 border-0">
                No users found.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import { useAuthStore, useToastStore } from '../store'

const authStore = useAuthStore()
const toastStore = useToastStore()
const users = ref([])
const searchQuery = ref('')

const fetchUsers = async () => {
  try {
    const res = await axios.get('/api/admin/users', {
      headers: { Authorization: `Bearer ${authStore.token}` }
    })
    users.value = res.data.users
  } catch (err) {
    toastStore.add({
      message: 'Failed to fetch users: ' + (err.response?.data?.msg || err.message),
      type: 'error'
    })
  }
}

const filteredUsers = computed(() => {
  if (!searchQuery.value) return users.value
  const q = searchQuery.value.toLowerCase()
  return users.value.filter(u => 
    u.username.toLowerCase().includes(q) || 
    u.id.toString().includes(q)
  )
})

onMounted(fetchUsers)
</script>

<style scoped>
.shadow-soft {
  box-shadow: 12px 12px 24px #b8b9be, -12px -12px 24px #ffffff;
  border-radius: 1rem;
  background-color: var(--primary);
}

.shadow-inset {
  box-shadow: inset 2px 2px 5px #b8b9be, inset -3px -3px 7px #ffffff;
  background-color: var(--primary);
  border: none;
  border-radius: 0.5rem;
  color: #44476a;
}

.shadow-inset:focus {
  box-shadow: inset 1px 1px 2px #b8b9be, inset -1px -1px 2px #ffffff;
  outline: none;
}

.btn-primary {
  background-color: var(--primary);
  color: var(--primary-text);
  border: none;
  box-shadow: 3px 3px 6px #b8b9be, -3px -3px 6px #ffffff;
  font-weight: 600;
  transition: all 0.2s ease;
}

.btn-primary:hover {
  box-shadow: inset 2px 2px 5px #b8b9be, inset -3px -3px 7px #ffffff;
  transform: translateY(1px);
}

.table {
  margin-bottom: 0;
  color: #44476a;
}

.table thead th {
  font-weight: 600;
  text-transform: uppercase;
  font-size: 0.85rem;
  letter-spacing: 0.5px;
}

.table tbody tr {
  transition: background-color 0.2s ease;
}

.table tbody tr:hover {
  background-color: rgba(255, 255, 255, 0.5);
}
</style>
