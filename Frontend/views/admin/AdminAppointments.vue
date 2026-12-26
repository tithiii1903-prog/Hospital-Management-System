<template>
  <div>
    <h3 class="mb-4"><i class="bi bi-calendar-check me-2 text-warning"></i>All Appointments</h3>
    <div class="d-flex gap-2 mb-3 flex-wrap">
      <select v-model="filterStatus" @change="load" class="form-select" style="width:180px">
        <option value="">All Status</option>
        <option>Booked</option><option>Completed</option><option>Cancelled</option>
      </select>
      <select v-model="filterTime" @change="load" class="form-select" style="width:180px">
        <option value="">All Time</option>
        <option value="upcoming">Upcoming</option>
        <option value="past">Past</option>
      </select>
    </div>

    <div v-if="msg" class="alert" :class="msgType">{{ msg }}</div>

    <table class="table table-bordered table-hover shadow-sm">
      <thead class="table-warning">
        <tr><th>ID</th><th>Patient</th><th>Doctor</th><th>Date</th><th>Time</th><th>Status</th><th>Update</th></tr>
      </thead>
      <tbody>
        <tr v-for="a in appointments" :key="a.id">
          <td>{{ a.id }}</td><td>{{ a.patient_name }}</td><td>{{ a.doctor_name }}</td>
          <td>{{ a.appointment_date }}</td><td>{{ a.appointment_time }}</td>
          <td>
            <span class="badge" :class="statusBadge(a.appointment_status)">
              {{ a.appointment_status }}
            </span>
          </td>
          <td>
            <select class="form-select form-select-sm" style="width:130px"
                    v-model="a.appointment_status" @change="updateStatus(a)">
              <option>Booked</option><option>Completed</option><option>Cancelled</option>
            </select>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script>
export default {
  data() {
    return { appointments:[], filterStatus:'', filterTime:'', msg:'', msgType:'alert-success' }
  },
  async mounted() { await this.load() },
  methods: {
    async load() {
      const p = {}
      if (this.filterStatus) p.status = this.filterStatus
      if (this.filterTime)   p.filter = this.filterTime
      this.appointments = await api.get('/appointment', p)
    },
    async updateStatus(a) {
      const res = await api.put(`/appointment/${a.id}`, { appointment_status: a.appointment_status })
      this.flash(res.message)
    },
    statusBadge(s) {
      return { Booked:'bg-primary', Completed:'bg-success', Cancelled:'bg-danger' }[s] || 'bg-secondary'
    },
    flash(msg, type='alert-success') {
      this.msg = msg; this.msgType = type
      setTimeout(() => this.msg = '', 3000)
    },
  },
}
</script>