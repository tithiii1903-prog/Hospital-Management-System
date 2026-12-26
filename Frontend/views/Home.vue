<template>
  <div class="container py-5 text-center">
    <h1 class="display-4 fw-bold text-primary">
      <i class="bi bi-hospital me-2"></i>Hospital Management System
    </h1>
    <p class="lead text-muted mt-3">
      Book appointments, manage doctors, and track treatments — all in one place.
    </p>
    <div class="mt-4 d-flex justify-content-center gap-3">
      <router-link to="/login"    class="btn btn-primary btn-lg">Login</router-link>
      <router-link to="/register" class="btn btn-outline-primary btn-lg">Register as Patient</router-link>
    </div>
  </div>
</template>