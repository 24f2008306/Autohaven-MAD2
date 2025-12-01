<template>
  <div class="container py-4">
    <div class="row mb-4">
      <div class="col-12">
        <h2 class="fw-bold text-dark">Parking Summary</h2>
      </div>
    </div>

    <!-- Stats Cards -->
    <div class="row g-4 mb-5">
      <div class="col-md-4">
        <div class="card p-4 shadow-soft border-0 text-center h-100">
          <h3 class="fw-bold text-primary mb-1">{{ stats.most_profitable_lot || '-' }}</h3>
          <p class="text-muted mb-0">Most Profitable Lot</p>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card p-4 shadow-soft border-0 text-center h-100">
          <h3 class="fw-bold text-success mb-1">₹{{ stats.total_revenue || 0 }}</h3>
          <p class="text-muted mb-0">Total Revenue</p>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card p-4 shadow-soft border-0 text-center h-100">
          <h3 class="fw-bold text-info mb-1">{{ stats.most_loyal_customer || '-' }}</h3>
          <p class="text-muted mb-0">Most Loyal Customer</p>
        </div>
      </div>
    </div>

    <!-- Charts Section -->
    <div class="row g-4 mb-5">
      <div class="col-md-6">
        <div class="card p-4 shadow-soft border-0 h-100">
          <h5 class="card-title mb-4 text-dark">Lot-wise Revenue (₹)</h5>
          <div class="chart-container">
            <Bar v-if="revenueChartData.labels" :data="revenueChartData" :options="chartOptions" />
          </div>
        </div>
      </div>
      <div class="col-md-6">
        <div class="card p-4 shadow-soft border-0 h-100">
          <h5 class="card-title mb-4 text-dark">Spot Availability</h5>
          <div class="chart-container">
            <Bar v-if="occupancyChartData.labels" :data="occupancyChartData" :options="stackedChartOptions" />
          </div>
        </div>
      </div>
    </div>

    <!-- Parking History Table -->
    <div class="card p-4 shadow-soft border-0">
      <h3 class="card-title mb-4 fw-bold">All Parking History</h3>
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead>
            <tr>
              <th scope="col" class="text-muted border-0">User</th>
              <th scope="col" class="text-muted border-0">Lot</th>
              <th scope="col" class="text-muted border-0">Spot</th>
              <th scope="col" class="text-muted border-0">Time In</th>
              <th scope="col" class="text-muted border-0">Time Out</th>
              <th scope="col" class="text-muted border-0">Cost (₹)</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="entry in history" :key="entry.id">
              <td class="fw-bold text-secondary border-0">{{ entry.username }}</td>
              <td class="border-0">{{ entry.lot_name }}</td>
              <td class="border-0">{{ entry.spot_id }}</td>
              <td class="border-0">{{ formatDate(entry.time_in) }}</td>
              <td class="border-0">{{ entry.time_out ? formatDate(entry.time_out) : '-' }}</td>
              <td class="border-0">{{ entry.cost !== null ? entry.cost : '-' }}</td>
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
const revenueChartData = ref({})
const occupancyChartData = ref({})

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { position: 'top' }
  }
}

const stackedChartOptions = {
  ...chartOptions,
  scales: {
    x: { stacked: true },
    y: { stacked: true }
  }
}

const fetchDashboardData = async () => {
  try {
    const res = await axios.get('/api/admin/dashboard', {
      headers: { Authorization: `Bearer ${authStore.token}` }
    })
    stats.value = res.data.stats
    
    // Prepare Revenue Chart
    revenueChartData.value = {
      labels: res.data.charts.labels,
      datasets: [{
        label: 'Revenue',
        backgroundColor: '#75e6da', // Teal-ish
        data: res.data.charts.revenues
      }]
    }

    // Prepare Occupancy Chart (Available vs Occupied)
    // We need to calculate available for each lot from the response
    const availableData = res.data.lots.map(l => l.available)
    const occupiedData = res.data.charts.occupancy

    occupancyChartData.value = {
      labels: res.data.charts.labels,
      datasets: [
        {
          label: 'Available',
          backgroundColor: '#6ef098', // Green
          data: availableData
        },
        {
          label: 'Occupied',
          backgroundColor: '#f56c6c', // Red
          data: occupiedData
        }
      ]
    }

  } catch (err) {
    console.error("Error fetching dashboard stats:", err)
  }
}

const fetchHistory = async () => {
  try {
    const res = await axios.get('/api/admin/history', {
      headers: { Authorization: `Bearer ${authStore.token}` }
    })
    history.value = res.data.history
  } catch (err) {
    console.error("Error fetching history:", err)
  }
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  return new Date(dateString).toLocaleString()
}

onMounted(() => {
  fetchDashboardData()
  fetchHistory()
})
</script>

<style scoped>
.shadow-soft {
  box-shadow: 12px 12px 24px #b8b9be, -12px -12px 24px #ffffff;
  border-radius: 1rem;
  background-color: var(--primary);
}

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
