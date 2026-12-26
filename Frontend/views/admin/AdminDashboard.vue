<template>
  <div>
    <h3 class="mb-4"><i class="bi bi-speedometer2 me-2 text-primary"></i>Admin Dashboard</h3>
    <div class="row g-4 mb-5">
      <div class="col-md-4" v-for="card in cards" :key="card.label">
        <div class="glass-card stat-card h-100" :style="{ borderLeftColor: card.color }">
          <div class="d-flex justify-content-between align-items-start">
            <div>
              <div class="text-muted small fw-bold text-uppercase mb-1">{{ card.label }}</div>
              <div class="fs-1 fw-bold">{{ card.value }}</div>
            </div>
            <div class="stat-icon" :style="{ color: card.color }">
              <i :class="card.icon"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Search -->
    <div class="glass-card p-4">
      <div>
        <h5 class="mb-3"><i class="bi bi-search me-2"></i>Search</h5>
        <div class="row g-2">
          <div class="col-md-8">
            <input v-model="q" class="form-control" placeholder="Name, specialization, phone, or ID…"
                   @keyup.enter="search"/>
          </div>
          <div class="col-md-2">
            <select v-model="searchType" class="form-select">
              <option value="all">All</option>
              <option value="doctor">Doctors</option>
              <option value="patient">Patients</option>
            </select>
          </div>
          <div class="col-md-2">
            <button class="btn btn-primary w-100" @click="search" :disabled="searching">
              <span v-if="searching" class="spinner-border spinner-border-sm me-1"></span>
              Search
            </button>
          </div>
        </div>

        <div v-if="searchError" class="alert alert-danger mt-3">
          <i class="bi bi-exclamation-triangle me-2"></i>{{ searchError }}
        </div>

        <div v-if="searched && !hasResults && !searchError" class="alert alert-info mt-3">
          <i class="bi bi-info-circle me-2"></i>No results found for "{{ lastQuery }}".
        </div>

        <div v-if="results.doctors && results.doctors.length" class="mt-4">
          <h6>Doctors</h6>
          <table class="table table-sm table-bordered">
            <thead class="table-light"><tr><th>Name</th><th>Specialization</th><th>Phone</th><th>Email</th></tr></thead>
            <tbody>
              <tr v-for="d in results.doctors" :key="d.id">
                <td>{{ d.name }}</td><td>{{ d.specialization }}</td><td>{{ d.phone }}</td>
                <td>{{ d.email }}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-if="results.patients && results.patients.length" class="mt-4">
          <h6>Patients</h6>
          <table class="table table-sm table-bordered">
            <thead class="table-light"><tr><th>Name</th><th>Email</th><th>Phone</th><th>Blood</th></tr></thead>
            <tbody>
              <tr v-for="p in results.patients" :key="p.id">
                <td>{{ p.name }}</td><td>{{ p.email }}</td><td>{{ p.phone }}</td><td>{{ p.bloodGroup }}</td>
              </tr>
            </tbody>
          </table>
        </div>
    </div>
  </div>
</div>
</template>

<script>
export default {
  data() {
    return {
      cards: [
        { label:'Total Doctors',      value:0, color:'#4361ee',   icon:'bi bi-person-badge' },
        { label:'Total Patients',     value:0, color:'#4cc9f0',   icon:'bi bi-people' },
        { label:'Total Appointments', value:0, color:'#7209b7',   icon:'bi bi-calendar-check' },
      ],
      q:'', searchType:'all', results:{},
      searching: false, searchError: '', searched: false, lastQuery: '',
    }
  },
  computed: {
    hasResults() {
      return (this.results.doctors && this.results.doctors.length > 0) ||
             (this.results.patients && this.results.patients.length > 0)
    }
  },
  async mounted() {
    try {
      const res = await api.get('/admin/dashboard')
      if (res.stats) {
        this.cards[0].value = res.stats.total_doctors
        this.cards[1].value = res.stats.total_patients
        this.cards[2].value = res.stats.total_appointments
      }
    } catch (e) {
      console.error('Dashboard load error:', e)
    }
  },
  methods: {
    async search() {
      if (!this.q.trim()) return
      this.searching = true
      this.searchError = ''
      this.results = {}
      this.lastQuery = this.q.trim()
      try {
        const res = await api.get('/admin/search', { q: this.q, type: this.searchType })
        if (res.message && !res.doctors && !res.patients) {
          this.searchError = res.message
        } else {
          this.results = res
        }
      } catch (e) {
        this.searchError = 'Search failed. Please try again.'
        console.error('Search error:', e)
      }
      this.searching = false
      this.searched = true
    },
  },
}
</script>