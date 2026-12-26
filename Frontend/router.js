const { createRouter, createWebHashHistory } = VueRouter

const Home               = () => loadSFC('views/Home.vue')
const Login              = () => loadSFC('views/Login.vue')
const Register           = () => loadSFC('views/Register.vue')
const AdminDashboard     = () => loadSFC('views/admin/AdminDashboard.vue')
const AdminDoctors       = () => loadSFC('views/admin/AdminDoctors.vue')
const AdminPatients      = () => loadSFC('views/admin/AdminPatients.vue')
const AdminAppointments  = () => loadSFC('views/admin/AdminAppointments.vue')
const AdminDepartments   = () => loadSFC('views/admin/AdminDepartments.vue')
const DoctorDashboard    = () => loadSFC('views/doctor/DoctorDashboard.vue')
const DoctorAppointments = () => loadSFC('views/doctor/DoctorAppointments.vue')
const DoctorPatients     = () => loadSFC('views/doctor/DoctorPatients.vue')
const DoctorAvailability = () => loadSFC('views/doctor/DoctorAvailability.vue')
const PatientDashboard   = () => loadSFC('views/patient/PatientDashboard.vue')
const PatientProfile     = () => loadSFC('views/patient/PatientProfile.vue')
const PatientDoctors     = () => loadSFC('views/patient/PatientDoctors.vue')
const PatientAppointments= () => loadSFC('views/patient/PatientAppointments.vue')
const PatientHistory     = () => loadSFC('views/patient/PatientHistory.vue')

const routes = [
  { path: '/',          redirect: '/login' },
  { path: '/login',     component: Login },
  { path: '/register',  component: Register },

  // Admin
  { path: '/admin',             component: AdminDashboard,    meta: { role: 'admin' } },
  { path: '/admin/doctors',     component: AdminDoctors,      meta: { role: 'admin' } },
  { path: '/admin/patients',    component: AdminPatients,     meta: { role: 'admin' } },
  { path: '/admin/appointments',component: AdminAppointments, meta: { role: 'admin' } },
  { path: '/admin/departments', component: AdminDepartments,  meta: { role: 'admin' } },

  // Doctor
  { path: '/doctor',              component: DoctorDashboard,    meta: { role: 'doctor' } },
  { path: '/doctor/appointments', component: DoctorAppointments, meta: { role: 'doctor' } },
  { path: '/doctor/patients',     component: DoctorPatients,     meta: { role: 'doctor' } },
  { path: '/doctor/availability', component: DoctorAvailability, meta: { role: 'doctor' } },

  // Patient
  { path: '/patient',              component: PatientDashboard,    meta: { role: 'patient' } },
  { path: '/patient/profile',      component: PatientProfile,      meta: { role: 'patient' } },
  { path: '/patient/doctors',      component: PatientDoctors,      meta: { role: 'patient' } },
  { path: '/patient/appointments', component: PatientAppointments, meta: { role: 'patient' } },
  { path: '/patient/history',      component: PatientHistory,      meta: { role: 'patient' } },
]

const router = createRouter({ history: createWebHashHistory(), routes })

router.beforeEach((to, from, next) => {
  const requiredRole = to.meta.role
  const userRole     = store.getters.role
  const loggedIn     = store.getters.isLoggedIn

  if (requiredRole && !loggedIn)          return next('/login')
  if (requiredRole && userRole !== requiredRole) return next('/')
  next()
})