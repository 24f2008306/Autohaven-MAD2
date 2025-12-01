<template>
  <div v-if="store.isVisible" class="confirmation-overlay">
    <div class="confirmation-dialog" role="dialog" aria-modal="true">
      <div class="dialog-header">
        <h5 class="dialog-title" :class="typeClass">{{ store.title }}</h5>
      </div>
      <div class="dialog-body">
        <p>{{ store.message }}</p>
      </div>
      <div class="dialog-footer">
        <button class="btn btn-deny" @click="store.cancel">
          {{ store.cancelLabel }}
        </button>
        <button class="btn btn-accept" @click="store.confirm">
          {{ store.confirmLabel }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useConfirmationStore } from '@/store/confirmation'

const store = useConfirmationStore()

const typeClass = computed(() => {
  return `text-${store.type}`
})
</script>

<style scoped>
.confirmation-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(230, 231, 238, 0.5); /* Semi-transparent soft background */
  backdrop-filter: blur(2px);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 10000;
  animation: fadeIn 0.2s ease-out;
}

.confirmation-dialog {
  background-color: var(--primary);
  border-radius: 1rem;
  padding: 2rem;
  width: 90%;
  max-width: 400px;
  box-shadow: 12px 12px 24px #b8b9be, -12px -12px 24px #ffffff;
  border: 1px solid rgba(255, 255, 255, 0.2);
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  animation: scaleIn 0.2s ease-out;
}

.dialog-header {
  text-align: center;
}

.dialog-title {
  font-weight: 700;
  margin: 0;
  font-size: 1.25rem;
}

.dialog-body {
  text-align: center;
  color: var(--gray);
  font-size: 1rem;
}

.dialog-footer {
  display: flex;
  justify-content: center;
  gap: 1.5rem;
}

.btn {
  padding: 0.5rem 1.5rem;
  border-radius: 0.5rem;
  font-weight: 600;
  transition: all 0.2s ease;
  border: none;
  cursor: pointer;
}

.btn-accept {
  background-color: var(--primary);
  color: var(--success);
  box-shadow: 3px 3px 6px #b8b9be, -3px -3px 6px #ffffff;
}

.btn-accept:hover {
  box-shadow: inset 2px 2px 5px #b8b9be, inset -3px -3px 7px #FFFFFF;
  transform: translateY(1px);
}

.btn-deny {
  background-color: var(--primary);
  color: var(--danger);
  box-shadow: 3px 3px 6px #b8b9be, -3px -3px 6px #ffffff;
}

.btn-deny:hover {
  box-shadow: inset 2px 2px 5px #b8b9be, inset -3px -3px 7px #FFFFFF;
  transform: translateY(1px);
}

/* Type specific text colors */
.text-warning { color: var(--warning); }
.text-danger { color: var(--danger); }
.text-info { color: var(--info); }
.text-success { color: var(--success); }

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes scaleIn {
  from { transform: scale(0.9); opacity: 0; }
  to { transform: scale(1); opacity: 1; }
}
</style>
