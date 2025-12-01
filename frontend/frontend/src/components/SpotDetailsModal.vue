<template>
  <div v-if="isVisible" class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-content" role="dialog" aria-modal="true">
      <div class="modal-header">
        <h5 class="modal-title">Parking Spot Details</h5>
        <button class="btn btn-back" @click="$emit('close')">&larr; Back</button>
      </div>

      <div class="modal-body" v-if="spotDetails">
        <div class="detail-row">
          <span class="label">Spot ID:</span>
          <span class="value">{{ spotDetails.id }}</span>
        </div>
        <div class="detail-row">
          <span class="label">Parking Lot:</span>
          <span class="value">{{ spotDetails.lot_id }} — {{ spotDetails.lot_name }}</span>
        </div>
        <div class="detail-row">
          <span class="label">Status:</span>
          <span class="status-badge" :class="spotDetails.status === 'A' ? 'status-available' : 'status-occupied'">
            {{ spotDetails.status === 'A' ? 'Available' : 'Occupied' }}
          </span>
        </div>

        <hr class="divider" />

        <!-- Occupied Details -->
        <div v-if="spotDetails.status === 'O' && spotDetails.reservation">
          <h6 class="section-title">Current Reservation Details</h6>
          <div class="detail-row">
            <span class="label">User ID:</span>
            <span class="value">{{ spotDetails.reservation.user_id }}</span>
          </div>
          <div class="detail-row">
            <span class="label">Username:</span>
            <span class="value">{{ spotDetails.reservation.username }}</span>
          </div>
          <div class="detail-row">
            <span class="label">Vehicle Number:</span>
            <span class="value">{{ spotDetails.reservation.vehicle_number }}</span>
          </div>
          <div class="detail-row">
            <span class="label">Start Time:</span>
            <span class="value">{{ formatDate(spotDetails.reservation.time_in) }}</span>
          </div>
        </div>

        <!-- Available Details -->
        <div v-else class="available-info">
          <p>This spot is currently available.</p>
        </div>
      </div>
      
      <div v-else class="modal-body text-center">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">Loading...</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  isVisible: {
    type: Boolean,
    required: true
  },
  spotDetails: {
    type: Object,
    default: null
  }
})

defineEmits(['close'])

const formatDate = (dateString) => {
  if (!dateString) return ''
  return new Date(dateString).toLocaleString()
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(230, 231, 238, 0.5);
  backdrop-filter: blur(2px);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 10000;
  animation: fadeIn 0.2s ease-out;
}

.modal-content {
  background-color: var(--primary);
  border-radius: 1rem;
  padding: 2rem;
  width: 90%;
  max-width: 500px;
  box-shadow: 12px 12px 24px #b8b9be, -12px -12px 24px #ffffff;
  border: 1px solid rgba(255, 255, 255, 0.2);
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  animation: scaleIn 0.2s ease-out;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.modal-title {
  font-weight: 700;
  margin: 0;
  font-size: 1.5rem;
  color: #44476a;
}

.btn-back {
  background-color: var(--primary);
  color: var(--primary-text); /* Assuming a text color variable or use #44476a */
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 0.5rem;
  box-shadow: 3px 3px 6px #b8b9be, -3px -3px 6px #ffffff;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  color: #44476a;
}

.btn-back:hover {
  box-shadow: inset 2px 2px 5px #b8b9be, inset -3px -3px 7px #FFFFFF;
  transform: translateY(1px);
}

.detail-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.75rem;
  align-items: center;
}

.label {
  font-weight: 600;
  color: #44476a;
}

.value {
  color: #6c757d;
}

.status-badge {
  padding: 0.25rem 1rem;
  border-radius: 0.5rem;
  font-weight: 600;
  box-shadow: inset 2px 2px 5px #b8b9be, inset -3px -3px 7px #ffffff;
}

.status-available {
  color: #198754; /* Green */
  background-color: #e6e7ee;
}

.status-occupied {
  color: #dc3545; /* Red */
  background-color: #e6e7ee;
}

.divider {
  border-top: 1px solid rgba(0,0,0,0.1);
  margin: 1.5rem 0;
}

.section-title {
  font-weight: 700;
  color: #44476a;
  margin-bottom: 1rem;
  font-size: 1.1rem;
}

.available-info {
  background-color: var(--primary);
  padding: 1rem;
  border-radius: 0.5rem;
  text-align: center;
  color: #198754;
  box-shadow: inset 2px 2px 5px #b8b9be, inset -3px -3px 7px #ffffff;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes scaleIn {
  from { transform: scale(0.9); opacity: 0; }
  to { transform: scale(1); opacity: 1; }
}
</style>
