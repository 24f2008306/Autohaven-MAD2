<template>
  <div class="container py-4">
    <div class="row mb-4">
      <div class="col-12">
        <h2 class="fw-bold text-dark fst-italic">Parking Summary</h2>
      </div>
    </div>

    <!-- Stats Cards -->
    <div class="card p-4 mb-4 shadow-soft">
      <div class="row text-center">
        <div class="col-md-4 mb-3 mb-md-0">
          <div class="card p-3 shadow-inset border-0">
            <h3 class="fw-bold text-dark">{{ stats.total_hours }}</h3>
            <p class="text-muted mb-0">Total Hours Parked</p>
          </div>
        </div>
        <div class="col-md-4 mb-3 mb-md-0">
          <div class="card p-3 shadow-inset border-0">
            <h3 class="fw-bold text-dark">₹{{ stats.total_cost }}</h3>
            <p class="text-muted mb-0">Total Parking Cost</p>
          </div>
        </div>
        <div class="col-md-4">
          <div class="card p-3 shadow-inset border-0">
            <h3 class="fw-bold text-dark">{{ stats.favourite_lot }}</h3>
            <p class="text-muted mb-0">Favourite Parking Lot</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Charts Section -->
    <div class="row mb-4">
      <div class="col-md-6 mb-4 mb-md-0">
        <div class="card p-4 shadow-soft h-100">
          <h5 class="card-title fw-bold mb-4">Lot-wise Expenditure (₹)</h5>
          <div style="height: 250px;">
             <Bar v-if="chartData.labels" :data="costChartData" :options="chartOptions" />
          </div>
        </div>
      </div>
      <div class="col-md-6">
        <div class="card p-4 shadow-soft h-100">
          <h5 class="card-title fw-bold mb-4">Lot-wise Usage (Hours)</h5>
          <div style="height: 250px;">
             <Bar v-if="chartData.labels" :data="hoursChartData" :options="chartOptions" />
          </div>
        </div>
      </div>
    </div>

    <!-- History Table -->
    <div class="card p-4 shadow-soft">
      <h3 class="card-title mb-4 fw-bold">Parking History</h3>
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead class="text-muted">
            <tr>
              <th>Lot</th>
              <th>Spot ID</th>
              <th>Time In</th>
              <th>Time Out</th>
              <th>Duration (hrs)</th>
              <th>Cost (₹)</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="res in history" :key="res.id">
              <td class="fw-bold">{{ res.lot_name }}</td>
              <td>{{ res.spot_id }}</td>
              <td>{{ formatTime(res.time_in) }}</td>
              <td>{{ formatTime(res.time_out) }}</td>
              <td>{{ res.diff_hours }}</td>
              <td>{{ res.cost ? '₹' + res.cost : '-' }}</td>
            </tr>
            <tr v-if="history.length === 0">
              <td colspan="6" class="text-center text-muted py-4">No past reservations found.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import { useAuthStore } from '../store'
import { Bar } from 'vue-chartjs'
import { Chart as ChartJS, Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale } from 'chart.js'

ChartJS.register(Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale)

const authStore = useAuthStore()
const stats = ref({ total_hours: 0, total_cost: 0, favourite_lot: '-' })
const history = ref([])
const chartData = ref({ labels: [], costs: [], hours: [] })

const fetchData = async () => {
  try {
    // We need to create this endpoint in backend/resources/user.py first!
    // Assuming it returns similar structure to MAD-1 summary
    const res = await axios.get('/api/user/summary', {
      headers: { Authorization: `Bearer ${authStore.token}` }
    })
    
    stats.value = {
        total_hours: res.data.total_hours,
        total_cost: res.data.total_cost,
        favourite_lot: res.data.favourite_lot
    }
    history.value = res.data.reservations
    
    chartData.value = {
        labels: res.data.lot_names,
        costs: res.data.lot_costs,
        hours: res.data.lot_hours
    }

  } catch (err) {
    console.error("Error fetching summary:", err)
  }
}

const costChartData = computed(() => ({
  labels: chartData.value.labels,
  datasets: [{
    label: '₹ Expenditure',
    data: chartData.value.costs,
    backgroundColor: 'rgba(78, 205, 196, 0.6)',
    borderColor: 'rgba(78, 205, 196, 0.8)',
    borderWidth: 2,
    borderRadius: 8
  }]
}))

const hoursChartData = computed(() => ({
  labels: chartData.value.labels,
  datasets: [{
    label: 'Hours Parked',
    data: chartData.value.hours,
    backgroundColor: 'rgba(255, 70, 84, 0.6)',
    borderColor: 'rgba(255, 70, 84, 0.8)',
    borderWidth: 2,
    borderRadius: 8
  }]
}))

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: { legend: { display: false } },
  scales: { y: { beginAtZero: true } }
}

const formatTime = (isoString) => {
  if(!isoString) return '-'
  return new Date(isoString).toLocaleString()
}

onMounted(fetchData)
</script>