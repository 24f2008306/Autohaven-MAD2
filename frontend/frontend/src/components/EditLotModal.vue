<template>
  <div v-if="isVisible" class="modal-overlay">
    <div class="modal-content" role="dialog" aria-modal="true">
      <div class="modal-header">
        <h5 class="modal-title">Edit Parking Lot</h5>
      </div>
      
      <div class="modal-body">
        <form @submit.prevent="handleSave">
          <div class="mb-3">
            <label class="form-label text-muted ms-1">Lot Name</label>
            <input type="text" class="form-control" v-model="formData.name" required>
          </div>

          <div class="mb-3">
            <label class="form-label text-muted ms-1">Price per Hour (₹)</label>
            <input type="number" step="1" class="form-control" v-model="formData.price_per_hour" required>
          </div>

          <div class="mb-3">
            <label class="form-label text-muted ms-1">Address</label>
            <input type="text" class="form-control" v-model="formData.address" required>
          </div>

          <div class="mb-3">
            <label class="form-label text-muted ms-1">Pin Code</label>
            <input type="text" class="form-control" v-model="formData.pin_code" required>
          </div>

          <div class="mb-3">
            <label class="form-label text-muted ms-1">Maximum Number of Spots <small>(Current: {{ lot.max_spots }})</small></label>
            <input type="number" class="form-control" v-model="formData.max_spots" required min="1">
            <div class="form-text mt-2">
              To add or remove spots, change the number (removal only possible if enough free spots are available).
            </div>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="$emit('close')">
              &larr; Cancel
            </button>
            <button type="submit" class="btn btn-primary">
              Save Changes
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  isVisible: {
    type: Boolean,
    required: true
  },
  lot: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['close', 'save'])

const formData = ref({
  name: '',
  price_per_hour: 0,
  address: '',
  pin_code: '',
  max_spots: 0
})

// Initialize form data when modal opens or lot changes
watch(() => props.lot, (newLot) => {
  if (newLot) {
    formData.value = {
      name: newLot.name,
      price_per_hour: newLot.price_per_hour,
      address: newLot.address,
      pin_code: newLot.pin_code,
      max_spots: newLot.max_spots
    }
  }
}, { immediate: true })

const handleSave = () => {
  // Handle both 'id' and 'lot_id' depending on what the backend returns
  const id = props.lot.lot_id || props.lot.id
  emit('save', { ...formData.value, id })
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
  text-align: center;
}

.modal-title {
  font-weight: 700;
  margin: 0;
  font-size: 1.5rem;
  color: #44476a;
}

.modal-footer {
  display: flex;
  justify-content: space-between;
  margin-top: 1rem;
}

.form-control {
  background: var(--primary);
  border: none;
  border-radius: 0.5rem;
  padding: 0.75rem 1rem;
  box-shadow: inset 2px 2px 5px #b8b9be, inset -3px -3px 7px #ffffff;
  color: #44476a;
  transition: all 0.2s ease;
}

.form-control:focus {
  outline: none;
  box-shadow: inset 1px 1px 2px #b8b9be, inset -1px -1px 2px #ffffff;
}

.btn {
  padding: 0.5rem 1.5rem;
  border-radius: 0.5rem;
  font-weight: 600;
  transition: all 0.2s ease;
  border: none;
  cursor: pointer;
}

.btn-primary {
  background-color: var(--primary);
  color: var(--success); /* Using success color for save action */
  box-shadow: 3px 3px 6px #b8b9be, -3px -3px 6px #ffffff;
}

.btn-primary:hover {
  box-shadow: inset 2px 2px 5px #b8b9be, inset -3px -3px 7px #FFFFFF;
  transform: translateY(1px);
}

.btn-secondary {
  background-color: var(--primary);
  color: var(--secondary);
  box-shadow: 3px 3px 6px #b8b9be, -3px -3px 6px #ffffff;
}

.btn-secondary:hover {
  box-shadow: inset 2px 2px 5px #b8b9be, inset -3px -3px 7px #FFFFFF;
  transform: translateY(1px);
}

.form-text {
  font-size: 0.875rem;
  color: var(--gray);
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
