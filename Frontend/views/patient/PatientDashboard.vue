<template>
  <div>
    <h3 class="mb-4"><i class="bi bi-person-circle me-2 text-primary"></i>
      Welcome, {{ (patient && patient.name) || (user && user.email) }}
    </h3>

    <!-- Stats cards -->
    <div class="row g-3 mb-4">
      <div class="col-md-4">
        <div class="glass-card stat-card h-100" style="border-left-color: #4361ee">
          <div class="d-flex justify-content-between align-items-start">
            <div>
              <div class="text-muted small fw-bold text-uppercase mb-1">Upcoming</div>
              <div class="fs-1 fw-bold" style="color: #4361ee">{{ upcomingCount }}</div>
            </div>
            <div class="stat-icon" style="color: #4361ee">
              <i class="bi bi-calendar-check"></i>
            </div>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="glass-card stat-card h-100" style="border-left-color: #4cc9f0">
          <div class="d-flex justify-content-between align-items-start">
            <div>
              <div class="text-muted small fw-bold text-uppercase mb-1">Departments</div>
              <div class="fs-1 fw-bold" style="color: #4cc9f0">{{ departments.length }}</div>
            </div>
            <div class="stat-icon" style="color: #4cc9f0">
              <i class="bi bi-building"></i>
            </div>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="glass-card stat-card h-100" style="border-left-color: #7209b7">
          <div class="d-flex justify-content-between align-items-start">
            <div>
              <div class="text-muted small fw-bold text-uppercase mb-1">Doctors</div>
              <div class="fs-1 fw-bold" style="color: #7209b7">{{ doctors.length }}</div>
            </div>
            <div class="stat-icon" style="color: #7209b7">
              <i class="bi bi-person-badge"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Departments -->
    <div class="glass-card p-4 mb-4">
      <div>
        <h5><i class="bi bi-building me-2 text-info"></i>Departments / Specializations</h5>
        <div class="d-flex flex-wrap gap-2 mt-3">
          <span v-for="d in departments" :key="d.id"
                class="badge bg-info bg-opacity-75 p-2 fs-6" style="cursor:pointer"
                @click="filterByDept(d.name)">
            {{ d.name }}
          </span>
          <span v-if="!departments.length" class="text-muted">No departments found.</span>
        </div>
      </div>
    </div>

    <!-- Doctors availability for next 7 days -->
    <div class="glass-card p-4">
      <div>
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h5 class="mb-0"><i class="bi bi-person-badge me-2 text-primary"></i>Doctors Available (Next 7 Days)</h5>
          <div class="d-flex gap-2 align-items-center">
            <input v-model="searchQuery" class="form-control form-control-sm" style="width:250px"
                   placeholder="Search by name, department, specialization…"
                   @keyup.enter="applySearch" />
            <button class="btn btn-sm btn-primary" @click="applySearch">
              <i class="bi bi-search"></i>
            </button>
            <button v-if="searchQuery" class="btn btn-sm btn-outline-secondary" @click="searchQuery=''; activeFilter=''">Clear</button>
          </div>
        </div>
        <div v-if="activeFilter" class="mb-2">
          <small class="text-muted">
            Showing results for: <span class="fw-bold text-primary">"{{ activeFilter }}"</span>
            <span class="text-muted ms-2">({{ filteredDoctors.length }} results)</span>
          </small>
        </div>
        <div class="table-responsive">
          <table class="table table-hover">
            <thead class="thead-light">
              <tr>
                <th>Doctor</th><th>Specialization</th><th>Department</th>
                <th>Availability</th><th>Phone</th><th>Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="d in filteredDoctors" :key="d.id" class="align-middle">
                <td class="fw-bold">Dr. {{ d.name }}</td>
                <td>{{ d.specialization }}</td>
                <td>{{ d.department_name || '—' }}</td>
                <td><span class="badge bg-info bg-opacity-10 text-info">{{ d.availability || 'Contact' }}</span></td>
                <td>{{ d.phone || '—' }}</td>
                <td>
                  <button @click="book(d)" class="btn btn-sm btn-primary">
                    <i class="bi bi-calendar-plus"></i>
                  </button>
                </td>
              </tr>
              <tr v-if="!filteredDoctors.length">
                <td colspan="6" class="text-center text-muted">
                  <i class="bi bi-info-circle me-2"></i>No doctors found matching your search.
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Booking Modal -->
    <div v-if="booking" class="modal d-block animate-fade" style="background:rgba(0,0,0,.5); backdrop-filter: blur(4px);">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content glass-card p-2 border-0 shadow-lg">
          <div class="modal-header border-0">
            <h5 class="modal-title fw-bold">
              <i class="bi bi-calendar-check me-2 text-primary"></i>Book with Dr. {{ booking.name }}
            </h5>
            <button type="button" class="btn-close" @click="booking = null"></button>
          </div>
          <div class="modal-body py-3">
            <div v-if="bookMsg" class="alert mb-3" :class="bookMsgType">{{ bookMsg }}</div>
            <div class="mb-3">
              <label class="form-label small fw-bold text-muted">Select Date</label>
              <input v-model="apptDate" type="date" class="form-control glass-card" :min="today" />
            </div>
            <div class="mb-4">
              <label class="form-label small fw-bold text-muted">Preferred Time</label>
              <input v-model="apptTime" type="time" class="form-control glass-card" />
            </div>
          </div>
          <div class="modal-footer border-0">
            <button type="button" class="btn btn-light px-4" @click="booking = null">Cancel</button>
            <button type="button" class="btn btn-primary px-4 shadow" @click="confirmBook" :disabled="!apptDate || !apptTime">
              Confirm Booking
            </button>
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
      patient: null,
      departments: [],
      doctors: [],
      upcomingCount: 0,
      searchQuery: '',
      activeFilter: '',
      booking: null,
      apptDate: '',
      apptTime: '',
      bookMsg: '',
      bookMsgType: 'alert-success',
    }
  },
  computed: {
    user() { return store.getters.user },
    today() { return new Date().toISOString().split('T')[0] },
    filteredDoctors() {
      if (!this.activeFilter) return this.doctors
      var f = this.activeFilter.toLowerCase()
      return this.doctors.filter(function(d) {
        return (d.name || '').toLowerCase().indexOf(f) !== -1 ||
               (d.department_name || '').toLowerCase().indexOf(f) !== -1 ||
               (d.specialization || '').toLowerCase().indexOf(f) !== -1 ||
               (d.phone || '').toLowerCase().indexOf(f) !== -1
      })
    },
  },
  async mounted() {
    try {
      var res = await api.get('/patient/dashboard')
      if (res.patient) {
        this.patient = res.patient
        this.departments = res.departments || []
        this.doctors = res.doctors || []
        this.upcomingCount = res.upcoming_appointments || 0
      }
    } catch (e) {
      console.error('Patient dashboard load error:', e)
    }
  },
  methods: {
    filterByDept(name) {
      this.searchQuery = name
      this.activeFilter = name
    },
    applySearch() {
      this.activeFilter = this.searchQuery.trim()
    },
    book(d) {
      this.booking = d
      this.bookMsg = ''
      this.apptDate = ''
      this.apptTime = ''
    },
    async confirmBook() {
      if (!this.apptDate || !this.apptTime) return
      
      try {
        var res = await api.post('/patient/appointments', {
          doctor_id: this.booking.id,
          appointment_date: this.apptDate,
          appointment_time: this.apptTime,
        })
        
        this.bookMsg = res.message
        this.bookMsgType = res.data ? 'alert-success' : 'alert-danger'
        
        if (res.data) {
          var self = this
          setTimeout(function() {
            self.booking = null
            self.$router.push('/patient/appointments')
          }, 1500)
        }
      } catch (e) {
        this.bookMsg = 'Booking failed. Please try again.'
        this.bookMsgType = 'alert-danger'
        console.error('Booking error:', e)
      }
    },
  },
}
</script>