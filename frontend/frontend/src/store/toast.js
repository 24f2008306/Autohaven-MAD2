import { defineStore } from 'pinia'

export const useToastStore = defineStore('toast', {
  state: () => ({
    toasts: []
  }),
  actions: {
    add(toast) {
      const id = Date.now()
      const defaults = {
        id,
        duration: 5000,
        type: 'info', // success, warning, error, info
        actions: []
      }
      const newToast = { ...defaults, ...toast }
      this.toasts.push(newToast)

      if (newToast.duration > 0) {
        setTimeout(() => {
          this.remove(id)
        }, newToast.duration)
      }
    },
    remove(id) {
      this.toasts = this.toasts.filter(t => t.id !== id)
    }
  }
})
