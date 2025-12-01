<template>
  <div class="container py-4">
    <div class="row mb-4">
      <div class="col-12">
        <h2 class="fw-bold text-dark">Parking Summary for {{ stats.username || authStore.user?.username }}</h2>
      </div>
    </div>

    <!-- Stats Cards -->
    <div class="row g-4 mb-5">
      <div class="col-md-4">
        <div class="card p-4 shadow-soft border-0 text-center h-100">
          <h3 class="fw-bold text-primary mb-1">{{ stats.total_hours || 0 }}</h3>
          <p class="text-muted mb-0">Total Hours Parked</p>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card p-4 shadow-soft border-0 text-center h-100">
          <h3 class="fw-bold text-success mb-1">₹{{ stats.total_cost || 0 }}</h3>
          <p class="text-muted mb-0">Total Parking Cost</p>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card p-4 shadow-soft border-0 text-center h-100">
          <h3 class="fw-bold text-info mb-1">{{ stats.favourite_lot || '-' }}</h3>
          <p class="text-muted mb-0">Favourite Parking Lot</p>
        </div>
      </div>
    </div>

    <!-- Charts Section -->
    <div class="row g-4 mb-5">
      <div class="col-md-6">
        <div class="card p-4 shadow-soft border-0 h-100">
          <h5 class="card-title mb-4 text-dark">Lot-wise Expenditure (₹)</h5>
          <div class="chart-container">
            <Bar v-if="expenditureChartData.labels" :data="expenditureChartData" :options="chartOptions" />
          </div>
        </div>
      </div>
      <div class="col-md-6">
        <div class="card p-4 shadow-soft border-0 h-100">
          <h5 class="card-title mb-4 text-dark">Lot-wise Usage (Hours)</h5>
          <div class="chart-container">
            <Bar v-if="usageChartData.labels" :data="usageChartData" :options="chartOptions" />
          </div>
        </div>
      </div>
    </div>

    <!-- Parking History Table -->
    <div class="card p-4 shadow-soft border-0">
      <div class="d-flex justify-content-between align-items-center mb-4">
        <h3 class="card-title mb-0 fw-bold">Parking History</h3>
        <!-- Export Button -->
        <button class="btn btn-sm btn-secondary shadow-soft" @click="triggerExport">
          <i class="bi bi-download"></i> Export History
        </button>
      </div>
      
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead>
            <tr>
              <th scope="col" class="text-muted border-0">Lot</th>
              <th scope="col" class="text-muted border-0">Spot ID</th>
              <th scope="col" class="text-muted border-0">Time In</th>
              <th scope="col" class="text-muted border-0">Time Out</th>
              <th scope="col" class="text-muted border-0">Duration (hrs)</th>
              <th scope="col" class="text-muted border-0">Cost (₹)</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="entry in history" :key="entry.id">
              <td class="fw-bold text-secondary border-0">{{ entry.lot_name }}</td>
              <td class="border-0">{{ entry.spot_id }}</td>
              <td class="border-0">{{ formatDate(entry.time_in) }}</td>
              <td class="border-0">{{ entry.time_out ? formatDate(entry.time_out) : '-' }}</td>
              <td class="border-0">{{ entry.diff_hours }}</td>
              <td class="border-0">{{ entry.cost }}</td>
            </tr>
            <tr v-if="history.length === 0">
              <td colspan="6" class="text-center text-muted py-4 border-0">
                No parking history found.
              </td>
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
import { useAuthStore, useToastStore } from '../store'
import {
  Chart as ChartJS,
  Title,
  Tooltip,
  Legend,
  BarElement,
  CategoryScale,
  LinearScale
} from 'chart.js'
import { Bar } from 'vue-chartjs'

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend)

const authStore = useAuthStore()
const toastStore = useToastStore()

const stats = ref({})
const history = ref([])
const expenditureChartData = ref({})
const usageChartData = ref({})

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { position: 'top' }
  }
}

const fetchSummaryData = async () => {
  try {
    const res = await axios.get('/api/user/summary', {
      headers: { Authorization: `Bearer ${authStore.token}` }
    })
    
    const data = res.data
    stats.value = {
      total_hours: data.total_hours,
      total_cost: data.total_cost,
      favourite_lot: data.favourite_lot,
      username: data.username
    }
    history.value = data.reservations

    // Prepare Expenditure Chart
    expenditureChartData.value = {
      labels: data.lot_names,
      datasets: [{
        label: 'Expenditure',
        backgroundColor: '#75e6da', // Teal-ish
        data: data.lot_costs
      }]
    }

    // Prepare Usage Chart
    usageChartData.value = {
      labels: data.lot_names,
      datasets: [{
        label: 'Hours Parked',
        backgroundColor: '#f56c6c', // Red
        data: data.lot_hours
      }]
    }

  } catch (err) {
    console.error("Error fetching user summary:", err)
    toastStore.add({
      message: 'Failed to load summary data',
      type: 'error'
    })
  }
}

const triggerExport = async () => {
  try {
    const res = await axios.post('/api/user/export', {}, {
       headers: { Authorization: `Bearer ${authStore.token}` },
       responseType: 'blob' // Important for file download
    })
    
    // Try using the File System Access API
    if (window.showSaveFilePicker) {
      try {
        const handle = await window.showSaveFilePicker({
          suggestedName: 'parking_history.csv',
          types: [{
            description: 'CSV File',
            accept: { 'text/csv': ['.csv'] },
          }],
        })
        const writable = await handle.createWritable()
        await writable.write(res.data)
        await writable.close()
        
        toastStore.add({
          message: "History exported successfully!",
          type: 'success'
        })
        return
      } catch (err) {
        if (err.name === 'AbortError') {
          return // User cancelled
        }
        console.warn("File System Access API failed, falling back to download link", err)
        // Fallthrough to legacy download
      }
    }

    // Fallback: Create a link to download the file
    const url = window.URL.createObjectURL(new Blob([res.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'parking_history.csv')
    document.body.appendChild(link)
    link.click()
    
    // Cleanup
    link.parentNode.removeChild(link)
    window.URL.revokeObjectURL(url)

    toastStore.add({
      message: "History exported successfully!",
      type: 'success'
    })
  } catch (err) {
     console.error("Export error:", err)
     toastStore.add({
      message: "Export failed",
      type: 'error'
    })
  }
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  return new Date(dateString).toLocaleString()
}

onMounted(fetchSummaryData)
</script>

<style scoped>
/* .shadow-soft {
  box-shadow: 12px 12px 24px #b8b9be, -12px -12px 24px #ffffff;
  border-radius: 1rem;
} */

.chart-container {
  position: relative;
  height: 300px;
  width: 100%;
}

.table {
  margin-bottom: 0;
  color: #44476a;
}

.table thead th {
  font-weight: 600;
  text-transform: uppercase;
  font-size: 0.85rem;
  letter-spacing: 0.5px;
}

.table tbody tr {
  transition: background-color 0.2s ease;
}

.table tbody tr:hover {
  background-color: rgba(255, 255, 255, 0.5);
}
</style>
