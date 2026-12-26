<template>
  <div>
    <h3 class="mb-4"><i class="bi bi-people me-2 text-success"></i>My Patients</h3>
    <div v-if="!patients.length" class="text-muted">No patients yet.</div>
    <div class="row g-3">
      <div class="col-md-4" v-for="p in patients" :key="p.id">
        <div class="card shadow-sm h-100">
          <div class="card-body">
            <h5 class="card-title"><i class="bi bi-person-circle me-2 text-success"></i>{{ p.name }}</h5>
            <p class="card-text text-muted mb-1"><i class="bi bi-envelope me-1"></i>{{ p.email }}</p>
            <p class="card-text mb-1">Age: {{ p.age }} | {{ p.gender }}</p>
            <p class="card-text mb-1"><i class="bi bi-phone me-1"></i>{{ p.phone }}</p>
            <p class="card-text"><i class="bi bi-droplet me-1 text-danger"></i>{{ p.bloodGroup }}</p>
          </div>
          <div class="card-footer">
            <button class="btn btn-sm btn-outline-primary w-100" @click="loadHistory(p.id)">
              <i class="bi bi-clock-history me-1"></i>View History
            </button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="selectedHistory" class="mt-4 card shadow-sm">
      <div class="card-body">
        <h5>Patient History</h5>
        <table class="table table-sm table-bordered">
          <thead class="table-light">
            <tr><th>Date</th><th>Time</th><th>Status</th><th>Diagnosis</th><th>Prescription</th></tr>
          </thead>
          <tbody>
            <tr v-for="h in selectedHistory" :key="h.id">
              <td>{{ h.appointment_date }}</td>
              <td>{{ h.appointment_time }}</td>
              <td><span class="badge" :class="badge(h.appointment_status)">{{ h.appointment_status }}</span></td>
              <td>{{ (h.treatment && h.treatment.diagnosis) || '—' }}</td>
              <td>{{ (h.treatment && h.treatment.prescription) || '—' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() { return { patients:[], selectedHistory:null } },
  async mounted() {
    const res = await api.get('/doctor/patients')
    this.patients = res.patients || []
  },
  methods: {
    async loadHistory(id) {
      const res = await api.get(`/doctor/patient/${id}/history`)
      this.selectedHistory = res.history || []
    },
    badge(s) {
      return { Booked:'bg-primary', Completed:'bg-success', Cancelled:'bg-danger' }[s] || 'bg-secondary'
    },
  },
}
</script>