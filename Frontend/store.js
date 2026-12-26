const { createStore } = Vuex

const store = createStore({
  state: {
    token: localStorage.getItem('token') || null,
    user : JSON.parse(localStorage.getItem('user') || 'null'),
  },
  getters: {
    isLoggedIn : s => !!s.token,
    role       : s => s.user?.roles?.[0] || null,
    token      : s => s.token,
    user       : s => s.user,
  },
  mutations: {
    SET_AUTH(state, { token, user }) {
      state.token = token
      state.user  = user
      localStorage.setItem('token', token)
      localStorage.setItem('user', JSON.stringify(user))
    },
    CLEAR_AUTH(state) {
      state.token = null
      state.user  = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    },
  },
  actions: {
    login({ commit }, payload) { commit('SET_AUTH', payload) },
    logout({ commit })         { commit('CLEAR_AUTH') },
  },
})