<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h3><i class="bi bi-building me-2 text-info"></i>Departments</h3>
      <button class="btn btn-primary" @click="openAdd">
        <i class="bi bi-plus-lg me-1"></i>Add Department
      </button>
    </div>
    <div v-if="msg" class="alert" :class="msgType">{{ msg }}</div>
    <div class="row g-3">
      <div class="col-md-4" v-for="d in depts" :key="d.id">
        <div class="card shadow-sm h-100">
          <div class="card-body">
            <h5 class="card-title">{{ d.name }}</h5>
            <p class="card-text text-muted small">{{ d.description }}</p>
          </div>
          <div class="card-footer d-flex gap-2">
            <button class="btn btn-sm btn-outline-primary" @click="openEdit(d)">Edit</button>
            <button class="btn btn-sm btn-outline-danger"  @click="deleteDept(d.id)">Delete</button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="showModal" class="modal d-block" style="background:rgba(0,0,0,.5)">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ editing ? 'Edit' : 'Add' }} Department</h5>
            <button class="btn-close" @click="showModal=false"></button>
          </div>
          <div class="modal-body">
            <div class="mb-2"><label class="form-label">Name *</label>
              <input v-model="form.name" class="form-control"/></div>
            <div class="mb-2"><label class="form-label">Description *</label>
              <textarea v-model="form.description" class="form-control" rows="3"></textarea></div>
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
    return { depts:[], showModal:false, editing:null, form:{ name:'', description:'' },
             msg:'', msgType:'alert-success' }
  },
  async mounted() { this.depts = await api.get('/department') },
  methods: {
    openAdd()  { this.editing=null; this.form={name:'',description:''}; this.showModal=true },
    openEdit(d){ this.editing=d.id; this.form={name:d.name,description:d.description}; this.showModal=true },
    async save() {
      const res = this.editing
        ? await api.put(`/department/${this.editing}`, this.form)
        : await api.post('/department', this.form)
      this.showModal = false
      this.flash(res.message)
      this.depts = await api.get('/department')
    },
    async deleteDept(id) {
      if (!confirm('Delete this department?')) return
      const res = await api.delete(`/department/${id}`)
      this.flash(res.message)
      this.depts = await api.get('/department')
    },
    flash(msg, type='alert-success') {
      this.msg = msg; this.msgType = type
      setTimeout(() => this.msg = '', 3000)
    },
  },
}
</script>