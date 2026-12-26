<template>
  <div>
    <h3 class="mb-4"><i class="bi bi-search me-2 text-success"></i>Find a Doctor</h3>
    <div class="input-group mb-4" style="max-width:460px">
      <input v-model="q" class="form-control" placeholder="Search by name or specialization…"
             @keyup.enter="search"/>
      <button class="btn btn-success" @click="search">Search</button>
      <button class="btn btn-outline-secondary" @click="q=''; search()">All</button>
    </div>

    <div class="row g-3">
      <div class="col-md-4" v-for="d in doctors" :key="d.id">
        <div class="card shadow-sm h-100">
          <div class="card-body">
            <h5 class="card-title"><i class="bi bi-person-badge me-2 text-primary"></i>Dr. {{ d.name }}</h5>
            <p class="card-text text-muted mb-1">{{ d.specialization }}</p>
            <p class="card-text mb-1"><i class="bi bi-clock me-1 text-warning"></i>{{ d.availability || 'N/A' }}</p>
            <p class="card-text"><i class="bi bi-phone me-1 text-success"></i>{{ d.phone || 'N/A' }}</p>
          </div>
          <div class="card-footer">
            <button class="btn btn-sm btn-primary w-100" @click="book(d)">
              <i class="bi bi-calendar-plus me-1"></i>Book Appointment
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Book modal -->
    <div v-if="booking" class="modal d-block" style="background:rgba(0,0,0,.5)">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Book with Dr. {{ booking.name }}</h5>
            <button class="btn-close" @click="booking=null"></button>
          </div>
          <div class="modal-body">
            <div v-if="bookMsg" class="alert" :class="bookMsgType">{{ bookMsg }}</div>
            <div class="mb-3">
              <label class="form-label">Date</label>
              <input v-model="apptDate" type="date" class="form-control" :min="today"/>
            </div>
            <div class="mb-3">
              <label class="form-label">Time</label>
              <input v-model="apptTime" type="time" class="form-control"/>
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="booking=null">Cancel</button>
            <button class="btn btn-primary" @click="confirmBook">Confirm Booking</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return { doctors:[], q:'', booking:null, apptDate:'', apptTime:'', bookMsg:'', bookMsgType:'alert-success' }
  },
  computed: { today() { return new Date().toISOString().split('T')[0] } },
  async mounted() { await this.search() },
  methods: {
    async search() {
      const p = this.q.trim() ? { q: this.q } : {}
      this.doctors = await api.get('/patient/doctors', p)
    },
    book(d) { this.booking = d; this.bookMsg = '' },
    async confirmBook() {
      const res = await api.post('/patient/appointments', {
        doctor_id: this.booking.id, appointment_date: this.apptDate, appointment_time: this.apptTime,
      })
      this.bookMsg = res.message
      this.bookMsgType = res.data ? 'alert-success' : 'alert-danger'
      if (res.data) setTimeout(() => { this.booking = null; this.$router.push('/patient/appointments') }, 1500)
    },
  },
}
</script>