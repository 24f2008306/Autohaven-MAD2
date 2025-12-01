import { defineStore } from 'pinia'

export const useConfirmationStore = defineStore('confirmation', {
  state: () => ({
    isVisible: false,
    title: '',
    message: '',
    confirmLabel: 'Accept',
    cancelLabel: 'Deny',
    type: 'warning', // warning, danger, info
    resolvePromise: null
  }),
  actions: {
    ask({ title, message, confirmLabel = 'Accept', cancelLabel = 'Deny', type = 'warning' }) {
      this.title = title
      this.message = message
      this.confirmLabel = confirmLabel
      this.cancelLabel = cancelLabel
      this.type = type
      this.isVisible = true

      return new Promise((resolve) => {
        this.resolvePromise = resolve
      })
    },
    confirm() {
      this.isVisible = false
      if (this.resolvePromise) {
        this.resolvePromise(true)
        this.resolvePromise = null
      }
    },
    cancel() {
      this.isVisible = false
      if (this.resolvePromise) {
        this.resolvePromise(false)
        this.resolvePromise = null
      }
    }
  }
})
