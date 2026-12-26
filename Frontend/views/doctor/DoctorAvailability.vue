<template>
  <div style="max-width:500px">
    <h3 class="mb-4"><i class="bi bi-clock me-2 text-warning"></i>My Availability</h3>
    <div v-if="msg" class="alert" :class="msgType">{{ msg }}</div>

    <div class="card shadow-sm mb-4">
      <div class="card-body">
        <p class="text-muted mb-1">Next 7 days:</p>
        <div class="d-flex flex-wrap gap-2 mb-3">
          <span v-for="d in next7" :key="d" class="badge bg-light text-dark border">{{ d }}</span>
        </div>
        <label class="form-label fw-bold">Current Availability</label>
        <input v-model="availability" class="form-control mb-3"
               placeholder="e.g. Mon-Fri 9am-5pm, Sat 9am-1pm"/>
        <button class="btn btn-warning w-100" @click="update">
          <i class="bi bi-save me-1"></i>Update Availability
        </button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() { return { availability:'', next7:[], msg:'', msgType:'alert-success' } },
  async mounted() {
    const res = await api.get('/doctor/availability')
    this.availability = res.availability || ''
    this.next7 = res.next_7_days || []
  },
  methods: {
    async update() {
      const res = await api.put('/doctor/availability', { availability: this.availability })
      this.msg = res.message
      this.msgType = res.availability ? 'alert-success' : 'alert-danger'
      setTimeout(() => this.msg='', 3000)
    },
  },
}
</script>