<template>
  <div class="container" style="max-width:420px;margin-top:80px">
    <div class="card shadow">
      <div class="card-body p-4">
        <h4 class="card-title text-center mb-4">
          <i class="bi bi-lock me-2 text-primary"></i>Login
        </h4>
        <div v-if="error" class="alert alert-danger">
          <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ error }}
        </div>
        <div class="mb-3">
          <label class="form-label">Email</label>
          <input v-model="email" type="email" class="form-control" placeholder="email@example.com"/>
        </div>
        <div class="mb-3">
          <label class="form-label">Password</label>
          <input v-model="password" type="password" class="form-control" placeholder="••••••••" @keyup.enter="login"/>
        </div>
        <button class="btn btn-primary w-100" @click="login" :disabled="loading">
          <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
          Login
        </button>
        <p class="text-center mt-3 text-muted">
          New patient? <router-link to="/register">Register here</router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data()  { return { email: '', password: '', error: '', loading: false } },
  methods: {
    async login() {
      this.loading = true; this.error = ''
      try {
        const res = await api.post('/login', { email: this.email, password: this.password })
        this.loading = false
        if (res.auth_token) {
          store.dispatch('login', { token: res.auth_token, user: res.user })
          const role = res.user.roles[0]
          if (role === 'admin')   this.$router.push('/admin')
          if (role === 'doctor')  this.$router.push('/doctor')
          if (role === 'patient') this.$router.push('/patient')
        } else {
          this.error = res.message || 'Login failed'
        }
      } catch (e) {
        this.loading = false
        this.error = 'Login failed. Please try again.'
      }
    },
  },
}
</script>