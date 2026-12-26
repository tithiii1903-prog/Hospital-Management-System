<template>
  <div class="container" style="max-width:480px;margin-top:60px">
    <div class="card shadow">
      <div class="card-body p-4">
        <h4 class="card-title text-center mb-4">
          <i class="bi bi-person-plus me-2 text-primary"></i>Patient Registration
        </h4>
        <div v-if="error"   class="alert alert-danger">{{ error }}</div>
        <div v-if="success" class="alert alert-success">{{ success }}</div>
        <div class="row g-3">
          <div class="col-12">
            <label class="form-label">Full Name *</label>
            <input v-model="form.fullName" class="form-control" placeholder="Your full name"/>
          </div>
          <div class="col-12">
            <label class="form-label">Email *</label>
            <input v-model="form.email" type="email" class="form-control"/>
          </div>
          <div class="col-12">
            <label class="form-label">Password *</label>
            <input v-model="form.password" type="password" class="form-control"/>
          </div>
          <div class="col-6">
            <label class="form-label">Age</label>
            <input v-model.number="form.age" type="number" class="form-control"/>
          </div>
          <div class="col-6">
            <label class="form-label">Gender</label>
            <select v-model="form.gender" class="form-select">
              <option value="">Select</option>
              <option>Male</option><option>Female</option><option>Other</option>
            </select>
          </div>
          <div class="col-6">
            <label class="form-label">Phone</label>
            <input v-model="form.phone" class="form-control"/>
          </div>
          <div class="col-6">
            <label class="form-label">Blood Group</label>
            <input v-model="form.bloodGroup" class="form-control" placeholder="e.g. O+"/>
          </div>
        </div>
        <button class="btn btn-primary w-100 mt-4" @click="register" :disabled="loading">
          <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
          Register
        </button>
        <p class="text-center mt-3">
          Already registered? <router-link to="/login">Login</router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      form: { fullName:'', email:'', password:'', age:'', gender:'', phone:'', bloodGroup:'' },
      error:'', success:'', loading:false,
    }
  },
  methods: {
    async register() {
      this.loading = true; this.error = ''; this.success = ''
      const res = await api.post('/register', this.form)
      this.loading = false
      if (res.user) {
        this.success = 'Registration successful! Please login.'
        setTimeout(() => this.$router.push('/login'), 1500)
      } else {
        this.error = res.message || 'Registration failed'
      }
    },
  },
}
</script>