// js/config.js
const BASE_URL = "http://127.0.0.1:8000"; // FastAPI backend

// Auth header for protected routes
function authHeader() {
  const token = localStorage.getItem("token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

// Redirect based on role
function redirectByRole(role) {
  if (role === "admin") window.location.href = "admin_dashboard.html";
  else window.location.href = "employee_dashboard.html";
}

// Logout function
function logout() {
  localStorage.clear();
  window.location.href = "index.html";
}
