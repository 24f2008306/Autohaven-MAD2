<template>
  <div class="parking-grid-container">
    <div class="parking-grid">
      <div 
        v-for="spot in spots" 
        :key="spot.id" 
        class="spot-box shadow-soft"
        :class="spot.status === 'A' ? 'spot-available' : 'spot-occupied'"
        :title="spot.status === 'A' ? 'Available' : 'Occupied'"
        @click="$emit('spot-click', spot)"
      >
        {{ spot.status }}
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  spots: {
    type: Array,
    required: true
  }
})
</script>

<style scoped>
.parking-grid-container {
  background-color: transparent;
  padding: 10px 0;
}

.parking-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: center;
}

.spot-box {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  font-weight: bold;
  font-size: 0.9rem;
  cursor: pointer;
  transition: transform 0.2s ease;
}

.spot-box:hover {
  transform: scale(1.05);
}

/* Available Style */
.spot-available {
  color: #28a745; /* Green text */
  background-color: #e6e7ee;
  border: 1px solid transparent;
}

/* Occupied Style */
.spot-occupied {
  color: #dc3545; /* Red text */
  background-color: #e6e7ee;
  border: 1px solid transparent; /* Optional: add border if needed to match exact UI */
}
</style>