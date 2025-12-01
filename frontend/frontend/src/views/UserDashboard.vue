<template>
  <div class="container py-4">
    <div class="row mb-4">
      <div class="col-12">
        <h2 class="fw-bold text-dark fst-italic">Hello, {{ username || 'User' }}</h2>
      </div>
    </div>

    <!-- Current Parking Section -->
    <div class="card p-4 mb-4 shadow-soft">
      <h3 class="card-title mb-3 fw-bold">Current Parking</h3>
      
      <div v-if="activeReservation" class="table-responsive">
        <table class="table align-middle mb-0">
          <thead class="text-muted fw-bold">
            <tr>
              <th>Lot</th>
              <th>Spot ID</th>
              <th>Start Time</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr class="fw-bold">
              <td>{{ activeReservation.lot_name }}</td>
              <td>{{ activeReservation.spot_id }}</td>
              <td>{{ formatTime(activeReservation.time_in) }}</td>
              <td>
                <button 
                  class="btn btn-sm btn-outline-danger shadow-soft fw-bold" 
                  @click="releaseSpot(activeReservation.reservation_id)"
                >
                  Release Spot
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-else class="alert shadow-inset border-0 text-muted mb-0">
        No current active reservation.
      </div>
    </div>

    <!-- Reserve Parking Section -->
    <div class="card p-4 mb-4 shadow-soft">
      <div class="d-flex justify-content-between align-items-center mb-4">
        <h3 class="card-title mb-0 fw-bold">Reserve a Parking Lot</h3>
      </div>

      <div class="row mb-4 align-items-center">
        <div class="col-md-5">
          <input 
            type="text" 
            class="form-control shadow-inset" 
            placeholder="Search by Lot Name, Address, or Pin Code"
            v-model="searchQuery"
          >
        </div>
        <div class="col-md-2">
           <button class="btn btn-primary w-100 shadow-soft" @click="fetchData">Search</button>
        </div>
      </div>

      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead class="text-muted">
            <tr>
              <th>Name</th>
              <th>Address</th>
              <th>Pin Code</th>
              <th>Price/Hour (₹)</th>
              <th>Spots (Avail/Total)</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="lot in parkingLots" :key="lot.id">
              <td class="fw-bold">{{ lot.name }}</td>
              <td class="text-muted">{{ lot.address }}</td>
              <td>{{ lot.pin_code }}</td>
              <td>{{ lot.price_per_hour }}</td>
              <td>
                <span :class="lot.available_spots > 0 ? 'text-success' : 'text-danger'">
                  {{ lot.available_spots }}
                </span> / {{ lot.max_spots }}
              </td>
              <td>
                <button 
                  class="btn btn-sm btn-outline-success shadow-soft fw-bold"
                  :disabled="lot.available_spots === 0 || activeReservation"
                  @click="bookSpot(lot.id)"
                >
                  Book
                </button>
              </td>
            </tr>
            <tr v-if="parkingLots.length === 0">
              <td colspan="6" class="text-center text-muted py-4">No parking lots found.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useAuthStore, useToastStore, useConfirmationStore } from '../store'

const authStore = useAuthStore()
const toastStore = useToastStore()
const confirmationStore = useConfirmationStore()
const activeReservation = ref(null)
const parkingLots = ref([])
const searchQuery = ref('')
const username = ref('')

const fetchData = async () => {
  try {
    const res = await axios.get('/api/user/dashboard', {
      params: { q: searchQuery.value },
      headers: { Authorization: `Bearer ${authStore.token}` }
    })
    activeReservation.value = res.data.active_reservation
    parkingLots.value = res.data.parking_lots
    username.value = res.data.username
  } catch (err) {
    console.error("Error fetching data", err)
  }
}

const bookSpot = async (lotId) => {
  try {
    await axios.post(`/api/user/book/${lotId}`, {}, {
      headers: { Authorization: `Bearer ${authStore.token}` }
    })
    toastStore.add({
      message: "Spot Booked Successfully!",
      type: 'success'
    })
    await fetchData()
  } catch (err) {
    toastStore.add({
      message: err.response?.data?.msg || "Booking failed",
      type: 'error'
    })
  }
}

const releaseSpot = async (reservationId) => {
  const confirmed = await confirmationStore.ask({
    title: 'Release Parking Spot',
    message: 'Are you sure you want to release this spot? This action cannot be undone.',
    confirmLabel: 'Yes, Release',
    cancelLabel: 'Cancel',
    type: 'warning'
  })

  if (!confirmed) return

  try {
    const res = await axios.post(`/api/user/release/${reservationId}`, {}, {
      headers: { Authorization: `Bearer ${authStore.token}` }
    })
    toastStore.add({
      message: `Spot released! Cost: ₹${res.data.cost}`,
      type: 'success'
    })
    await fetchData()
  } catch (err) {
    toastStore.add({
      message: err.response?.data?.msg || "Release failed",
      type: 'error'
    })
  }
}

const triggerExport = async () => {
  try {
    const res = await axios.post('/api/user/export', {}, {
       headers: { Authorization: `Bearer ${authStore.token}` }
    })
    toastStore.add({
      message: res.data.msg,
      type: 'success'
    })
  } catch (err) {
     toastStore.add({
      message: "Export failed",
      type: 'error'
    })
  }
}

const formatTime = (isoString) => {
  if(!isoString) return ''
  return new Date(isoString).toLocaleString()
}

onMounted(fetchData)
</script>