<template>
  <div class="toast-item" :class="typeClass" role="alert">
    <div class="toast-content">
      <div class="toast-icon">
        <i v-if="type === 'success'" class="bi bi-check-circle-fill"></i>
        <i v-else-if="type === 'warning'" class="bi bi-exclamation-triangle-fill"></i>
        <i v-else-if="type === 'error'" class="bi bi-x-circle-fill"></i>
        <i v-else class="bi bi-info-circle-fill"></i>
      </div>
      <div class="toast-message">{{ message }}</div>
      <div v-if="actions && actions.length" class="toast-actions">
        <button
          v-for="(action, index) in actions"
          :key="index"
          class="btn btn-sm"
          :class="action.class || 'btn-light'"
          @click="handleAction(action)"
        >
          {{ action.label }}
        </button>
      </div>
      <button type="button" class="btn-close" aria-label="Close" @click="$emit('close')">
        <i class="bi bi-x-lg"></i>
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  message: {
    type: String,
    required: true
  },
  type: {
    type: String,
    default: 'info',
    validator: (value) => ['success', 'warning', 'error', 'info'].includes(value)
  },
  actions: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['close'])

const handleAction = (action) => {
  if (action.onClick) {
    action.onClick()
  }
  emit('close')
}

const typeClass = computed(() => {
  return `toast-${props.type}`
})
</script>

<style scoped>
.toast-item {
  background-color: var(--primary);
  border-radius: 0.55rem;
  padding: 1rem;
  margin-bottom: 1rem;
  box-shadow: 6px 6px 12px #b8b9be, -6px -6px 12px #ffffff;
  border: 1px solid rgba(255, 255, 255, 0.2);
  min-width: 300px;
  max-width: 400px;
  display: flex;
  align-items: center;
  transition: all 0.3s ease;
  animation: slideIn 0.3s ease forwards;
}

.toast-content {
  display: flex;
  align-items: center;
  width: 100%;
  flex-wrap: wrap;
}

.toast-icon {
  margin-right: 0.75rem;
  font-size: 1.25rem;
}

.toast-message {
  flex-grow: 1;
  color: var(--gray);
  font-weight: 500;
}

.btn-close {
  background: transparent;
  border: none;
  font-size: 1.25rem;
  line-height: 1;
  color: var(--gray);
  opacity: 0.5;
  cursor: pointer;
  padding: 0;
  margin-left: 0.5rem;
}

.btn-close:hover {
  opacity: 1;
}

/* Type-specific styling */
/* Type-specific styling */
.toast-success .toast-icon,
.toast-success .toast-message {
  color: var(--success);
}

.toast-warning .toast-icon,
.toast-warning .toast-message {
  color: var(--warning);
}

.toast-error .toast-icon,
.toast-error .toast-message {
  color: var(--danger);
}

.toast-info .toast-icon,
.toast-info .toast-message {
  color: var(--info);
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateX(100%);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.toast-actions {
  display: flex;
  gap: 0.5rem;
  margin-left: auto;
  margin-right: 1rem;
}

.toast-actions .btn {
  padding: 0.25rem 0.5rem;
  font-size: 0.875rem;
}
</style>
