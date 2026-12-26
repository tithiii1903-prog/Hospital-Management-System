<template>
  <div>
    <h3 class="mb-4"><i class="bi bi-calendar-check me-2 text-primary"></i>My Appointments</h3>
    <div class="d-flex gap-2 mb-3">
      <button v-for="f in filters" :key="f.v"
              class="btn btn-sm" :class="active===f.v ? 'btn-primary':'btn-outline-primary'"
              @click="active=f.v; load()">{{ f.l }}</button>
    </div>
    <div v-if="msg" class="alert alert-success">{{ msg }}</div>

    <div class="accordion" id="apptAcc">
      <div class="accordion-item" v-for="a in appointments" :key="a.id">
        <h2 class="accordion-header">
          <button class="accordion-button collapsed" data-bs-toggle="collapse"
                  :data-bs-target="`#ap${a.id}`">
            <span class="me-3 fw-bold">#{{ a.id }}</span>
            {{ a.appointment_date }} {{ a.appointment_time }}
            <span class="badge ms-3" :class="statusBadge(a.appointment_status)">
              {{ a.appointment_status }}
            </span>
          </button>
        </h2>
        <div :id="`ap${a.id}`" class="accordion-collapse collapse">
          <div class="accordion-body">
            <p><strong>Patient ID:</strong> {{ a.patient_id }}</p>
            <div v-if="a.appointment_status === 'Booked'" class="d-flex gap-2 mb-3">
              <button class="btn btn-sm btn-success" @click="updateStatus(a,'Completed')">
                Mark Completed
              </button>
              <button class="btn btn-sm btn-danger"  @click="updateStatus(a,'Cancelled')">
                Cancel
              </button>
            </div>

            <!-- Treatment form for completed appointments -->
            <div v-if="a.appointment_status === 'Completed'" class="border rounded p-3 mt-2">
              <h6 class="text-success">Treatment Record</h6>
              <div class="mb-2"><label class="form-label">Diagnosis</label>
                <input v-model="a._diag" class="form-control" placeholder="Diagnosis"/></div>
              <div class="mb-2"><label class="form-label">Prescription</label>
                <input v-model="a._presc" class="form-control" placeholder="Prescription"/></div>
              <div class="mb-2"><label class="form-label">Notes</label>
                <textarea v-model="a._notes" class="form-control" rows="2"></textarea></div>
              <div class="mb-3"><label class="form-label">Next Visit Suggested (Optional)</label>
                <input type="date" v-model="a._next" class="form-control"/></div>
              <button class="btn btn-sm btn-primary" @click="saveTreatment(a)">Save Treatment</button>
            </div>

            <!-- Patient history link -->
            <button class="btn btn-sm btn-outline-secondary mt-2"
                    @click="viewHistory(a.patient_id)">
              <i class="bi bi-clock-history me-1"></i>Full Patient History
            </button>
            <div v-if="history[a.patient_id]" class="mt-2">
              <div class="table-responsive">
                <table class="table table-sm table-bordered">
                  <thead><tr><th>Date</th><th>Status</th><th>Diagnosis</th></tr></thead>
                  <tbody>
                    <tr v-for="h in history[a.patient_id]" :key="h.id">
                      <td>{{ h.appointment_date }}</td>
                      <td>{{ h.appointment_status }}</td>
                      <td>{{ h.treatment?.diagnosis || '—' }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      appointments:[],
      filters:[{v:'all',l:'All'},{v:'today',l:'Today'},{v:'week',l:'This Week'},{v:'past',l:'Past'}],
      active:'all', msg:'', history:{},
    }
  },
  async mounted() { await this.load() },
  methods: {
    async load() {
      const p = this.active !== 'all' ? { filter: this.active } : {}
      const res = await api.get('/doctor/appointments', p)
      this.appointments = res.map(a => ({ ...a, _diag:'', _presc:'', _notes:'', _next:'' }))
    },
    async updateStatus(a, status) {
      const res = await api.put(`/doctor/appointments/${a.id}`, { appointment_status: status })
      this.msg = res.message
      setTimeout(() => this.msg='', 3000)
      await this.load()
    },
    async saveTreatment(a) {
      const body = { 
        appointment_id: a.id, 
        diagnosis: a._diag, 
        prescription: a._presc, 
        treatment_notes: a._notes,
        next_visit_suggested: a._next || null
      }
      const res  = await api.post('/doctor/treatment', body)
      this.msg = res.message
      setTimeout(() => this.msg='', 3000)
    },
    async viewHistory(patientId) {
      if (this.history[patientId]) { delete this.history[patientId]; return }
      const res = await api.get(`/doctor/patient/${patientId}/history`)
      this.history = { ...this.history, [patientId]: res.history || [] }
    },
    statusBadge(s) {
      return { Booked:'bg-primary', Completed:'bg-success', Cancelled:'bg-danger' }[s] || 'bg-secondary'
    },
  },
}
</script>