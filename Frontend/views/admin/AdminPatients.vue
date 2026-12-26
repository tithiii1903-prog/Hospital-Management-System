<template>
  <div>
    <h3 class="mb-4"><i class="bi bi-people me-2 text-primary"></i>Manage Patients</h3>
    <div v-if="msg" class="alert" :class="msgType">{{ msg }}</div>
    <table class="table table-bordered table-hover shadow-sm">
      <thead class="table-primary">
        <tr><th>Name</th><th>Email</th><th>Age</th><th>Gender</th><th>Phone</th><th>Blood</th><th>Actions</th></tr>
      </thead>
      <tbody>
        <tr v-for="p in patients" :key="p.id">
          <td>{{ p.name }}</td><td>{{ p.email }}</td><td>{{ p.age }}</td>
          <td>{{ p.gender }}</td><td>{{ p.phone }}</td><td>{{ p.bloodGroup }}</td>
          <td>
            <button class="btn btn-sm btn-outline-primary me-1" @click="openEdit(p)">Edit</button>
            <button class="btn btn-sm btn-danger" @click="blacklist(p.id)">Blacklist</button>
          </td>
        </tr>
      </tbody>
    </table>

    <div v-if="showModal" class="modal d-block" style="background:rgba(0,0,0,.5)">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Edit Patient</h5>
            <button class="btn-close" @click="showModal=false"></button>
          </div>
          <div class="modal-body row g-2">
            <div class="col-6"><label class="form-label">Full Name</label>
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
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="showModal=false">Cancel</button>
            <button class="btn btn-primary" @click="save">Save</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return { patients:[], showModal:false, editingId:null,
             form:{ fullName:'',age:'',gender:'',phone:'',bloodGroup:'' }, msg:'', msgType:'alert-success' }
  },
  async mounted() { this.patients = await api.get('/patient') },
  methods: {
    openEdit(p) {
      this.editingId = p.id
      this.form = { fullName:p.name, age:p.age, gender:p.gender, phone:p.phone, bloodGroup:p.bloodGroup }
      this.showModal = true
    },
    async save() {
      const res = await api.put(`/patient/${this.editingId}`, this.form)
      this.showModal = false
      this.flash(res.message)
      this.patients = await api.get('/patient')
    },
    async blacklist(id) {
      if (!confirm('Are you sure you want to blacklist this patient? They will be removed from the list and unable to login.')) return
      const res = await api.delete(`/patient/${id}`)
      this.flash(res.message)
      this.patients = await api.get('/patient')
    },
    flash(msg, type='alert-success') {
      this.msg = msg; this.msgType = type
      setTimeout(() => this.msg = '', 3000)
    },
  },
}
</script>