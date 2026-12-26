<template>
  <div>
    <h3 class="mb-4"><i class="bi bi-calendar-check me-2 text-warning"></i>My Appointments</h3>
    <div v-if="msg" class="alert" :class="msgType">{{ msg }}</div>
    <div v-if="!appointments.length" class="text-muted">No upcoming appointments.</div>

    <div class="card shadow-sm mb-3" v-for="a in appointments" :key="a.id">
      <div class="card-body d-flex justify-content-between align-items-start flex-wrap gap-3">
        <div>
          <h6 class="mb-1"><i class="bi bi-calendar me-2 text-warning"></i>{{ a.appointment_date }} at {{ a.appointment_time }}</h6>
          <p class="mb-1 text-muted small"><i class="bi bi-person-badge me-1"></i>Dr. {{ a.doctor_name || 'N/A' }} — {{ a.specialization || '' }}</p>
          <span class="badge" :class="statusBadge(a.appointment_status)">{{ a.appointment_status }}</span>
        </div>
        <div class="d-flex gap-2">
          <button class="btn btn-sm btn-outline-primary" @click="openReschedule(a)">
            <i class="bi bi-pencil me-1"></i>Reschedule
          </button>
          <button class="btn btn-sm btn-outline-danger" @click="cancel(a.id)">
            <i class="bi bi-x-circle me-1"></i>Cancel
          </button>
        </div>
      </div>
    </div>

    <!-- Reschedule modal -->
    <div v-if="rescheduling" class="modal d-block" style="background:rgba(0,0,0,.5)">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Reschedule Appointment</h5>
            <button class="btn-close" @click="rescheduling=null"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3"><label class="form-label">New Date</label>
              <input v-model="newDate" type="date" class="form-control" :min="today"/></div>
            <div class="mb-3"><label class="form-label">New Time</label>
              <input v-model="newTime" type="time" class="form-control"/></div>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="rescheduling=null">Cancel</button>
            <button class="btn btn-primary" @click="confirmReschedule">Save</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return { appointments:[], rescheduling:null, newDate:'', newTime:'', msg:'', msgType:'alert-success' }
  },
  computed: { today() { return new Date().toISOString().split('T')[0] } },
  async mounted() { await this.load() },
  methods: {
    async load() { this.appointments = await api.get('/patient/appointments') },
    openReschedule(a) { this.rescheduling = a; this.newDate = a.appointment_date; this.newTime = a.appointment_time },
    async confirmReschedule() {
      const res = await api.put(`/patient/appointments/${this.rescheduling.id}`,
        { appointment_date: this.newDate, appointment_time: this.newTime })
      this.rescheduling = null
      this.flash(res.message, res.data ? 'alert-success':'alert-danger')
      await this.load()
    },
    async cancel(id) {
      if (!confirm('Cancel this appointment?')) return
      const res = await api.delete(`/patient/appointments/${id}`)
      this.flash(res.message)
      await this.load()
    },
    flash(msg, type='alert-success') {
      this.msg = msg; this.msgType = type
      setTimeout(() => this.msg='', 3000)
    },
    statusBadge(s) {
      return { Booked:'bg-primary', Completed:'bg-success', Cancelled:'bg-danger' }[s] || 'bg-secondary'
    },
  },
}
</script>