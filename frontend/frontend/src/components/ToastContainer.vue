<template>
  <div class="toast-container">
    <Toast
      v-for="toast in store.toasts"
      :key="toast.id"
      :message="toast.message"
      :type="toast.type"
      @close="store.remove(toast.id)"
    />
  </div>
</template>

<script setup>
import { useToastStore } from '@/store/toast'
import Toast from './Toast.vue'

const store = useToastStore()
</script>

<style scoped>
.toast-container {
  position: fixed;
  bottom: 20px;
  right: 20px;
  z-index: 9999;
  display: flex;
  flex-direction: column;
  gap: 10px;
  pointer-events: none; /* Allow clicks to pass through container area */
}

.toast-container > * {
  pointer-events: auto; /* Re-enable clicks on toasts */
}
</style>
