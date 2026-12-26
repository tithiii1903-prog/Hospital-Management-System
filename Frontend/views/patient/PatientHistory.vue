<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h3><i class="bi bi-clock-history me-2 text-info"></i>Treatment History</h3>
      <button class="btn btn-outline-info" @click="exportCsv" :disabled="exporting">
        <i class="bi bi-download me-1"></i>
        {{ exporting ? 'Exporting…' : 'Export CSV to Email' }}
      </button>
    </div>

    <div v-if="msg" class="alert" :class="msgType">{{ msg }}</div>
    <div v-if="!history.length" class="text-muted">No past appointments.</div>

    <div class="accordion" id="histAcc">
      <div class="accordion-item" v-for="h in history" :key="h.id">
        <h2 class="accordion-header">
          <button class="accordion-button collapsed" data-bs-toggle="collapse"
                  :data-bs-target="`#h${h.id}`">
            <span class="me-3 fw-bold">{{ h.appointment_date }}</span>
            Dr. {{ h.doctor_name }} — {{ h.specialization }}
            <span class="badge ms-3" :class="badge(h.appointment_status)">
              {{ h.appointment_status }}
            </span>
          </button>
        </h2>
        <div :id="`h${h.id}`" class="accordion-collapse collapse">
          <div class="accordion-body">
            <div v-if="h.treatment" class="row g-3">
              <div class="col-md-3">
                <div class="border rounded p-3 h-100">
                  <p class="text-muted small mb-1">Diagnosis</p>
                  <p class="fw-bold">{{ h.treatment.diagnosis }}</p>
                </div>
              </div>
              <div class="col-md-3">
                <div class="border rounded p-3 h-100">
                  <p class="text-muted small mb-1">Prescription</p>
                  <p class="fw-bold">{{ h.treatment.prescription }}</p>
                </div>
              </div>
              <div class="col-md-3">
                <div class="border rounded p-3 h-100">
                  <p class="text-muted small mb-1">Next Visit</p>
                  <p class="fw-bold text-primary">{{ h.treatment.next_visit_suggested || '—' }}</p>
                </div>
              </div>
              <div class="col-md-3">
                <div class="border rounded p-3 h-100">
                  <p class="text-muted small mb-1">Doctor Notes</p>
                  <p>{{ h.treatment.treatment_notes }}</p>
                </div>
              </div>
            </div>
            <div v-else class="text-muted fst-italic">No treatment recorded for this appointment.</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() { return { history:[], msg:'', msgType:'alert-success', exporting:false } },
  async mounted() {
    const res = await api.get('/patient/history')
    this.history = res.history || []
  },
  methods: {
    async exportCsv() {
      this.exporting = true
      try {
        const res = await api.post('/patient/export/csv')
        if (res.csv) {
          const blob = new Blob([res.csv], { type: 'text/csv;charset=utf-8;' })
          const url = URL.createObjectURL(blob)
          const a = document.createElement('a')
          a.href = url
          a.download = res.filename || 'treatment_history.csv'
          document.body.appendChild(a)
          a.click()
          document.body.removeChild(a)
          URL.revokeObjectURL(url)
        }
        this.msg = res.message || 'Export completed'
        this.msgType = res.csv ? 'alert-success' : 'alert-danger'
      } catch (e) {
        this.msg = 'Export failed. Please try again.'
        this.msgType = 'alert-danger'
      } finally {
        this.exporting = false
        setTimeout(() => this.msg='', 5000)
      }
    },
    badge(s) {
      return { Booked:'bg-primary', Completed:'bg-success', Cancelled:'bg-danger' }[s] || 'bg-secondary'
    },
  },
}
</script>