<template>
  <div class="container py-4">
    <div class="row mb-4">
      <div class="col-12">
        <h2 class="fw-bold text-dark">Hello, Admin</h2>
      </div>
    </div>

    <!-- Parking Lots Section -->
    <div class="card p-4 mb-5 shadow-soft">
      <h3 class="card-title mb-4 fw-bold">Parking Lots</h3>
      
      <!-- Search Bar -->
      <div class="row mb-4">
        <div class="col-md-6">
          <div class="input-group">
            <input 
              type="text" 
              class="form-control shadow-inset" 
              placeholder="Search by Lot Name or Address" 
              v-model="searchQuery"
            >
            <button class="btn btn-primary ms-2" @click="fetchLots">Search</button>
          </div>
        </div>
      </div>

      <!-- Lots Grid -->
      <div class="row g-4">
        <div class="col-md-6 col-lg-6" v-for="lot in filteredLots" :key="lot.lot_id">
          <div class="card h-100 p-4 shadow-soft border-0">
            <div class="d-flex justify-content-between align-items-start mb-3">
              <div>
                <h5 class="card-title fw-bold mb-1">{{ lot.name }}</h5>
                <p class="card-text text-muted small mb-2">{{ lot.address }} - {{ lot.pin_code }}</p>
                <span class="badge bg-light text-dark shadow-inset p-2 border">
                  ₹{{ lot.price_per_hour }}/hr
                </span>
              </div>
              <div class="d-flex gap-2">
                <button class="btn btn-sm btn-outline-secondary shadow-soft" @click="editLot(lot)">
                  Edit
                </button>
                <button class="btn btn-sm btn-outline-danger shadow-soft" @click="deleteLot(lot.lot_id)">
                  Delete
                </button>
              </div>
            </div>

            <!-- Spots Grid Component -->
            <div class="mb-3">
              <ParkingMap :spots="lot.spots" @spot-click="handleSpotClick" />
            </div>

            <div class="mt-auto text-start pt-3 border-top">
              <small class="text-muted">
                Available: {{ lot.available }} | Occupied: {{ lot.occupied }}
              </small>
            </div>
          </div>
        </div>
        
        <div v-if="filteredLots.length === 0" class="col-12 text-center text-muted fst-italic">
          No parking lots found.
        </div>
      </div>
    </div>

    <!-- Add New Lot Section -->
    <div class="card p-4 shadow-soft">
      <h3 class="card-title mb-4 fw-bold">Add New Parking Lot</h3>
      <form @submit.prevent="addLot">
        <div class="row g-3">
          <div class="col-md-3">
            <input type="text" class="form-control shadow-inset" v-model="newLot.name" placeholder="Lot Name" required>
          </div>
          <div class="col-md-2">
            <input type="number" class="form-control shadow-inset" v-model="newLot.price_per_hour" placeholder="Price/Hour" required min="0">
          </div>
          <div class="col-md-3">
            <input type="text" class="form-control shadow-inset" v-model="newLot.address" placeholder="Address" required>
          </div>
          <div class="col-md-2">
            <input type="text" class="form-control shadow-inset" v-model="newLot.pin_code" placeholder="Pin Code" required>
          </div>
          <div class="col-md-2">
            <input type="number" class="form-control shadow-inset" v-model="newLot.max_spots" placeholder="Spots" required min="1">
          </div>
          <div class="col-12 mt-4">
            <button type="submit" class="btn btn-outline-success shadow-soft fw-bold px-4">Add Lot</button>
          </div>
        </div>
      </form>
    </div>

    <EditLotModal 
      v-if="showEditModal" 
      :isVisible="showEditModal" 
      :lot="editingLot" 
      @close="showEditModal = false" 
      @save="handleSaveLot" 
    />

    <SpotDetailsModal
      v-if="showSpotModal"
      :isVisible="showSpotModal"
      :spotDetails="selectedSpotDetails"
      @close="showSpotModal = false"
    />
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import { useAuthStore, useToastStore, useConfirmationStore } from '../store'
import ParkingMap from '../components/ParkingMap.vue' // Ensure this is imported!
import EditLotModal from '../components/EditLotModal.vue'
import SpotDetailsModal from '../components/SpotDetailsModal.vue'

const authStore = useAuthStore()
const toastStore = useToastStore()
const confirmationStore = useConfirmationStore()
const lots = ref([])
const searchQuery = ref('')
const newLot = ref({
  name: '',
  address: '',
  pin_code: '',
  price_per_hour: '',
  max_spots: ''
})

const showEditModal = ref(false)
const editingLot = ref(null)

const showSpotModal = ref(false)
const selectedSpotDetails = ref(null)

// Fetch data
const fetchLots = async () => {
  try {
    const res = await axios.get('/api/admin/dashboard', {
      headers: { Authorization: `Bearer ${authStore.token}` }
    })
    // Map backend response to frontend expected structure if needed
    // The backend returns 'lots' which is a list of objects containing 'spots'
    lots.value = res.data.lots 
  } catch (err) {
    console.error("Error fetching lots:", err)
  }
}

// Add Lot
const addLot = async () => {
  try {
    await axios.post('/api/admin/lot', newLot.value, {
      headers: { Authorization: `Bearer ${authStore.token}` }
    })
    newLot.value = { name: '', price_per_hour: '', address: '', pin_code: '', max_spots: '' }
    toastStore.add({
      message: "Parking Lot Added Successfully!",
      type: 'success'
    })
    await fetchLots()
  } catch (err) {
    toastStore.add({
      message: 'Failed to add lot: ' + (err.response?.data?.msg || err.message),
      type: 'error'
    })
  }
}

// Delete Lot
const deleteLot = async (id) => {
  const confirmed = await confirmationStore.ask({
    title: 'Delete Parking Lot',
    message: 'Are you sure you want to delete this parking lot? Only empty lots can be deleted.',
    confirmLabel: 'Yes, Delete',
    cancelLabel: 'Cancel',
    type: 'danger'
  })

  if (!confirmed) return

  try {
    await axios.delete(`/api/admin/lot/${id}`, {
      headers: { Authorization: `Bearer ${authStore.token}` }
    })
    toastStore.add({
      message: "Parking Lot Deleted Successfully!",
      type: 'success'
    })
    await fetchLots()
  } catch (err) {
    toastStore.add({
      message: 'Failed to delete: ' + (err.response?.data?.msg || err.message),
      type: 'error'
    })
  }
}

// Edit Lot
const editLot = (lot) => {
  editingLot.value = lot
  showEditModal.value = true
}

const handleSaveLot = async (updatedLot) => {
  try {
    await axios.put(`/api/admin/lot/${updatedLot.id}`, updatedLot, {
      headers: { Authorization: `Bearer ${authStore.token}` }
    })
    toastStore.add({
      message: "Parking Lot Updated Successfully!",
      type: 'success'
    })
    showEditModal.value = false
    await fetchLots()
  } catch (err) {
    toastStore.add({
      message: 'Failed to update: ' + (err.response?.data?.msg || err.message),
      type: 'error'
    })
  }
}

// Handle Spot Click
const handleSpotClick = async (spot) => {
  try {
    const res = await axios.get(`/api/admin/spot/${spot.id}`, {
      headers: { Authorization: `Bearer ${authStore.token}` }
    })
    selectedSpotDetails.value = res.data
    showSpotModal.value = true
  } catch (err) {
    toastStore.add({
      message: 'Failed to fetch spot details',
      type: 'error'
    })
  }
}

// Search Filter
const filteredLots = computed(() => {
  if (!searchQuery.value) return lots.value
  const q = searchQuery.value.toLowerCase()
  return lots.value.filter(l => 
    l.name.toLowerCase().includes(q) || 
    l.address.toLowerCase().includes(q)
  )
})

onMounted(fetchLots)
</script>