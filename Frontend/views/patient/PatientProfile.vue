<template>
  <div style="max-width:500px">
    <h3 class="mb-4"><i class="bi bi-person-fill me-2 text-primary"></i>My Profile</h3>
    <div v-if="msg" class="alert" :class="msgType">{{ msg }}</div>
    <div class="card shadow-sm">
      <div class="card-body row g-3">
        <div class="col-12"><label class="form-label">Full Name</label>
          <input v-model="form.fullName" class="form-control"/></div>
        <div class="col-6"><label class="form-label">Age</label>
          <input v-model.number="form.age" type="number" class="form-control"/></div>
        <div class="col-6"><label class="form-label">Gender</label>
          <select v-model="form.gender" class="form-select">
            <option>Male</option><option>Female</option><option>Other</option>
          </select></div>
        <div class="col-6"><label class="form-label">Phone</label>
          <input v-model="form.phone" class="form-control"/></div>
        <div class="col-6"><label class="form-label">Blood Group</label>
          <input v-model="form.bloodGroup" class="form-control"/></div>
        <div class="col-12">
          <button class="btn btn-primary w-100" @click="save">
            <i class="bi bi-save me-1"></i>Save Changes
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return { form:{ fullName:'',age:'',gender:'',phone:'',bloodGroup:'' }, msg:'', msgType:'alert-success' }
  },
  async mounted() {
    const res = await api.get('/patient/profile')
    this.form = { fullName:res.name, age:res.age, gender:res.gender, phone:res.phone, bloodGroup:res.bloodGroup }
  },
  methods: {
    async save() {
      const res = await api.put('/patient/profile', this.form)
      this.msg = res.message
      this.msgType = res.data ? 'alert-success' : 'alert-danger'
      setTimeout(() => this.msg='', 3000)
    },
  },
}
</script>