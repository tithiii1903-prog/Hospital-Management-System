<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h3><i class="bi bi-person-badge me-2 text-primary"></i>Manage Doctors</h3>
      <button class="btn btn-primary" @click="openAdd">
        <i class="bi bi-plus-lg me-1"></i>Add Doctor
      </button>
    </div>

    <div v-if="msg" class="alert" :class="msgType">{{ msg }}</div>

    <table class="table table-bordered table-hover shadow-sm">
      <thead class="table-primary">
        <tr><th>Name</th><th>Email</th><th>Specialization</th><th>Department</th><th>Phone</th><th>Availability</th><th>Actions</th></tr>
      </thead>
      <tbody>
        <tr v-for="d in doctors" :key="d.id">
          <td>{{ d.name }}</td><td>{{ d.email }}</td><td>{{ d.specialization }}</td>
          <td>{{ getDeptName(d.department_id) }}</td>
          <td>{{ d.phone }}</td><td>{{ d.availability }}</td>
          <td>
            <button class="btn btn-sm btn-outline-primary me-1" @click="openEdit(d)">Edit</button>
            <button class="btn btn-sm btn-danger" @click="deactivate(d.id)">Blacklist</button>
          </td>
        </tr>
      </tbody>
    </table>

    <!-- Modal -->
    <div v-if="showModal" class="modal d-block" style="background:rgba(0,0,0,.5)">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ editing ? 'Edit Doctor' : 'Add Doctor' }}</h5>
            <button class="btn-close" @click="showModal=false"></button>
          </div>
          <div class="modal-body">
            <template v-if="!editing">
              <div class="mb-2">
                <label class="form-label">Email *</label>
                <input v-model="form.email" class="form-control"/>
              </div>
              <div class="mb-2">
                <label class="form-label">Password *</label>
                <input v-model="form.password" type="password" class="form-control"/>
              </div>
            </template>
            <div class="mb-2">
              <label class="form-label">Full Name *</label>
              <input v-model="form.full_name" class="form-control"/>
            </div>
            <div class="mb-2">
              <label class="form-label">Specialization *</label>
              <input v-model="form.specialization" class="form-control"/>
            </div>
            <div class="mb-2">
              <label class="form-label">Department</label>
              <select v-model="form.department_id" class="form-select">
                <option value="">Select Department</option>
                <option v-for="dep in departments" :key="dep.id" :value="dep.id">
                  {{ dep.name }}
                </option>
              </select>
            </div>
            <div class="mb-2">
              <label class="form-label">Phone</label>
              <input v-model="form.phone" class="form-control"/>
            </div>
            <div class="mb-2">
              <label class="form-label">Availability</label>
              <input v-model="form.availability" class="form-control" placeholder="e.g. Mon-Fri 9am-5pm"/>
            </div>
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
    return {
      doctors:[], departments:[], showModal:false, editing:null,
      form:{ email:'',password:'',full_name:'',specialization:'',department_id:'',phone:'',availability:'' },
      msg:'', msgType:'alert-success',
    }
  },
  async mounted() {
    await this.load()
    this.departments = await api.get('/department')
  },
  methods: {
    async load() {
      this.doctors = await api.get('/doctor')
    },
    getDeptName(id) {
      if (!id) return '—'
      const d = this.departments.find(x => x.id === id)
      return d ? d.name : '—'
    },
    openAdd() {
      this.editing = null
      this.form = { email:'',password:'',full_name:'',specialization:'',department_id:'',phone:'',availability:'' }
      this.showModal = true
    },
    openEdit(d) {
      this.editing = d.id
      this.form = { full_name: d.name, specialization: d.specialization, department_id: d.department_id || '', phone: d.phone, availability: d.availability }
      this.showModal = true
    },
    async save() {
      let res
      if (this.editing) {
        res = await api.put(`/doctor/${this.editing}`, this.form)
      } else {
        res = await api.post('/doctor', this.form)
      }
      this.showModal = false
      this.flash(res.message, res.data ? 'alert-success' : 'alert-danger')
      await this.load()
    },
    async deactivate(id) {
      if (!confirm('Are you sure you want to blacklist this doctor? They will be removed from the list and unable to login.')) return
      const res = await api.delete(`/doctor/${id}`)
      this.flash(res.message)
      await this.load()
    },
    flash(msg, type='alert-success') {
      this.msg = msg; this.msgType = type
      setTimeout(() => this.msg = '', 3000)
    },
  },
}
</script>