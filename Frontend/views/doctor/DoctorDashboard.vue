<template>
  <div>
    <h3 class="mb-4"><i class="bi bi-speedometer2 me-2 text-primary"></i>Doctor Dashboard</h3>
    <div v-if="data">
      <div class="row g-4 mb-5">
        <div class="col-md-6">
          <div class="glass-card stat-card h-100" style="border-left-color: #4361ee">
            <div class="p-4">
              <h5 class="text-primary mb-3">
                <i class="bi bi-calendar-day me-2"></i>Today's Appointments
                <span class="badge bg-primary ms-2">{{ data.today_appointments.length }}</span>
              </h5>
              <div v-if="!data.today_appointments.length" class="text-muted small">No scheduled visits for today</div>
              <ul class="list-group list-group-flush mt-2">
                <li class="list-group-item px-0" v-for="a in data.today_appointments" :key="a.id">
                  <div class="d-flex justify-content-between align-items-center">
                    <div>
                      <i class="bi bi-clock me-2 text-muted"></i>{{ a.appointment_time }}
                      <span class="ms-2 fw-bold">{{ a.patient_name }}</span>
                    </div>
                    <span class="badge bg-primary bg-opacity-10 text-primary">#{{ a.id }}</span>
                  </div>
                </li>
              </ul>
            </div>
          </div>
        </div>
        <div class="col-md-6">
          <div class="glass-card stat-card h-100" style="border-left-color: #7209b7">
            <div class="p-4">
              <h5 class="text-secondary mb-3">
                <i class="bi bi-calendar-week me-2"></i>Weekly Outlook
                <span class="badge bg-secondary ms-2">{{ data.week_appointments.length }}</span>
              </h5>
              <ul class="list-group list-group-flush mt-2">
                <li class="list-group-item px-0" v-for="a in data.week_appointments" :key="a.id">
                  <div class="d-flex justify-content-between">
                    <span>
                      <span class="fw-bold text-muted small">{{ a.appointment_date }}</span>
                      <span class="ms-2 fw-bold">{{ a.patient_name }}</span>
                    </span>
                    <span class="text-muted small">{{ a.appointment_time }}</span>
                  </div>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>

      <!-- Patient Search -->
      <div class="glass-card p-4 mb-4">
        <h5 class="mb-3"><i class="bi bi-search me-2 text-success"></i>Search My Patients</h5>
        <div class="input-group mb-3" style="max-width:500px">
          <input v-model="patientQuery" class="form-control" placeholder="Search by name, email, phone…"
                 @keyup.enter="filterPatients" />
          <button class="btn btn-success" @click="filterPatients">
            <i class="bi bi-search me-1"></i>Search
          </button>
          <button class="btn btn-outline-secondary" @click="patientQuery=''; filterPatients()">Clear</button>
        </div>
        <div v-if="patientsLoading" class="text-muted"><span class="spinner-border spinner-border-sm me-2"></span>Loading patients…</div>
        <div v-if="patientError" class="alert alert-danger"><i class="bi bi-exclamation-triangle me-2"></i>{{ patientError }}</div>
        <div v-if="patientSearched && !filteredPatients.length && !patientError" class="alert alert-info">
          <i class="bi bi-info-circle me-2"></i>No patients found matching "{{ patientQuery }}".
        </div>
        <div v-if="filteredPatients.length" class="table-responsive">
          <table class="table table-sm table-bordered table-hover">
            <thead class="table-light">
              <tr><th>Name</th><th>Email</th><th>Age</th><th>Gender</th><th>Phone</th><th>Blood Group</th><th>Action</th></tr>
            </thead>
            <tbody>
              <tr v-for="p in filteredPatients" :key="p.id">
                <td class="fw-bold">{{ p.name }}</td>
                <td>{{ p.email }}</td>
                <td>{{ p.age }}</td>
                <td>{{ p.gender }}</td>
                <td>{{ p.phone }}</td>
                <td>{{ p.bloodGroup }}</td>
                <td>
                  <button class="btn btn-sm btn-outline-primary" @click="viewHistory(p.id)">
                    <i class="bi bi-clock-history me-1"></i>History
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Patient History Modal -->
        <div v-if="selectedHistory" class="mt-3 card shadow-sm">
          <div class="card-header d-flex justify-content-between align-items-center">
            <h6 class="mb-0"><i class="bi bi-clock-history me-2"></i>Patient History</h6>
            <button class="btn btn-sm btn-outline-secondary" @click="selectedHistory = null">Close</button>
          </div>
          <div class="card-body">
            <table class="table table-sm table-bordered">
              <thead class="table-light">
                <tr><th>Date</th><th>Time</th><th>Status</th><th>Diagnosis</th><th>Prescription</th></tr>
              </thead>
              <tbody>
                <tr v-for="h in selectedHistory" :key="h.id">
                  <td>{{ h.appointment_date }}</td>
                  <td>{{ h.appointment_time }}</td>
                  <td>
                    <span class="badge" :class="statusBadge(h.appointment_status)">{{ h.appointment_status }}</span>
                  </td>
                  <td>{{ (h.treatment && h.treatment.diagnosis) || '—' }}</td>
                  <td>{{ (h.treatment && h.treatment.prescription) || '—' }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div class="d-flex gap-2 flex-wrap">
        <router-link to="/doctor/appointments" class="btn btn-outline-primary">
          <i class="bi bi-calendar-check me-1"></i>All Appointments
        </router-link>
        <router-link to="/doctor/patients"    class="btn btn-outline-success">
          <i class="bi bi-people me-1"></i>My Patients
        </router-link>
        <router-link to="/doctor/availability" class="btn btn-outline-warning">
          <i class="bi bi-clock me-1"></i>Update Availability
        </router-link>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      data: null,
      allPatients: [],
      filteredPatients: [],
      patientQuery: '',
      patientsLoading: false,
      patientError: '',
      patientSearched: false,
      selectedHistory: null,
    }
  },
  async mounted() {
    try {
      this.data = await api.get('/doctor/dashboard')
    } catch (e) {
      console.error('Dashboard load error:', e)
    }
    await this.loadPatients()
  },
  methods: {
    async loadPatients() {
      this.patientsLoading = true
      this.patientError = ''
      try {
        const res = await api.get('/doctor/patients')
        this.allPatients = res.patients || []
        this.filteredPatients = this.allPatients
      } catch (e) {
        this.patientError = 'Failed to load patients.'
        console.error('Load patients error:', e)
      }
      this.patientsLoading = false
    },
    filterPatients() {
      this.patientSearched = true
      const q = this.patientQuery.trim().toLowerCase()
      if (!q) {
        this.filteredPatients = this.allPatients
        this.patientSearched = false
        return
      }
      this.filteredPatients = this.allPatients.filter(p =>
        (p.name || '').toLowerCase().includes(q) ||
        (p.email || '').toLowerCase().includes(q) ||
        (p.phone || '').toLowerCase().includes(q) ||
        (p.bloodGroup || '').toLowerCase().includes(q)
      )
    },
    async viewHistory(patientId) {
      try {
        const res = await api.get('/doctor/patient/' + patientId + '/history')
        this.selectedHistory = res.history || []
      } catch (e) {
        console.error('History load error:', e)
      }
    },
    statusBadge(s) {
      return { Booked:'bg-primary', Completed:'bg-success', Cancelled:'bg-danger' }[s] || 'bg-secondary'
    },
  },
}
</script>