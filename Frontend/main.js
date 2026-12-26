const { createApp }  = Vue
const { useStore }   = Vuex
const { useRouter }  = VueRouter

window.api = {
  BASE: (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1')
    ? 'http://localhost:5000/api'
    : 'https://hospital-management-system-ykwv.onrender.com/api',

  headers() {
    const token = localStorage.getItem('token')
    return {
      'Content-Type'        : 'application/json',
      'Authentication-Token': token || '',
    }
  },

  async get(path, params = {}) {
    const url = new URL(this.BASE + path, window.location.origin)
    Object.keys(params).forEach(k => url.searchParams.append(k, params[k]))
    const res = await fetch(url, { headers: this.headers() })
    return res.json()
  },

  async post(path, body) {
    const res = await fetch(this.BASE + path, {
      method : 'POST',
      headers: this.headers(),
      body   : JSON.stringify(body),
    })
    return res.json()
  },

  async put(path, body) {
    const res = await fetch(this.BASE + path, {
      method : 'PUT',
      headers: this.headers(),
      body   : JSON.stringify(body),
    })
    return res.json()
  },

  async delete(path) {
    const res = await fetch(this.BASE + path, {
      method : 'DELETE',
      headers: this.headers(),
    })
    return res.json()
  },
}

const App = {
  template: `
    <nav class="navbar navbar-expand-lg navbar-dark navbar-brown px-4">
      <span class="navbar-brand fw-bold">
        <i class="bi bi-hospital me-2"></i><em>Hospital Management System</em>
      </span>
      <div class="ms-auto d-flex gap-2">
        <template v-if="!loggedIn">
          <router-link class="btn btn-outline-light btn-sm" to="/login">Login</router-link>
          <router-link class="btn btn-light btn-sm" to="/register">Register</router-link>
        </template>
        <template v-else>
          <span class="text-white me-3 align-self-center">
            <i class="bi bi-person-circle me-1"></i>{{ user && user.email }}
            <span class="badge bg-warning text-dark ms-1">{{ role }}</span>
          </span>
          <button class="btn btn-outline-light btn-sm" @click="logout">
            <i class="bi bi-box-arrow-right me-1"></i>Logout
          </button>
        </template>
      </div>
    </nav>

    <div class="d-flex" style="min-height:calc(100vh - 56px)">
      <!-- Sidebar for logged-in users -->
      <div v-if="loggedIn" class="sidebar-brown" style="width:220px;min-height:100%">
        <div class="list-group list-group-flush mt-2">
          <template v-if="role === 'admin'">
            <router-link to="/admin"              class="list-group-item list-group-item-action">
              <i class="bi bi-speedometer2 me-2"></i>Dashboard</router-link>
            <router-link to="/admin/doctors"      class="list-group-item list-group-item-action">
              <i class="bi bi-person-badge me-2"></i>Doctors</router-link>
            <router-link to="/admin/patients"     class="list-group-item list-group-item-action">
              <i class="bi bi-people me-2"></i>Patients</router-link>
            <router-link to="/admin/appointments" class="list-group-item list-group-item-action">
              <i class="bi bi-calendar-check me-2"></i>Appointments</router-link>
            <router-link to="/admin/departments"  class="list-group-item list-group-item-action">
              <i class="bi bi-building me-2"></i>Departments</router-link>
          </template>
          <template v-if="role === 'doctor'">
            <router-link to="/doctor"              class="list-group-item list-group-item-action">
              <i class="bi bi-speedometer2 me-2"></i>Dashboard</router-link>
            <router-link to="/doctor/appointments" class="list-group-item list-group-item-action">
              <i class="bi bi-calendar-check me-2"></i>Appointments</router-link>
            <router-link to="/doctor/patients"     class="list-group-item list-group-item-action">
              <i class="bi bi-people me-2"></i>My Patients</router-link>
            <router-link to="/doctor/availability" class="list-group-item list-group-item-action">
              <i class="bi bi-clock me-2"></i>Availability</router-link>
          </template>
          <template v-if="role === 'patient'">
            <router-link to="/patient"              class="list-group-item list-group-item-action">
              <i class="bi bi-speedometer2 me-2"></i>Dashboard</router-link>
            <router-link to="/patient/profile"      class="list-group-item list-group-item-action">
              <i class="bi bi-person-fill me-2"></i>My Profile</router-link>
            <router-link to="/patient/appointments" class="list-group-item list-group-item-action">
              <i class="bi bi-calendar-check me-2"></i>Appointments</router-link>
            <router-link to="/patient/history"      class="list-group-item list-group-item-action">
              <i class="bi bi-clock-history me-2"></i>History</router-link>
          </template>
        </div>
      </div>

      <!-- Main content -->
      <div class="flex-grow-1 p-4 animate-fade">
        <router-view />
      </div>
    </div>
  `,
  computed: {
    loggedIn() { return store.getters.isLoggedIn },
    user()     { return store.getters.user },
    role()     { return store.getters.role },
  },
  methods: {
    async logout() {
      await api.post('/logout')
      store.dispatch('logout')
      router.push('/login')
    },
  },
}

const app = createApp(App)
app.use(store)
app.use(router)
app.mount('#app')