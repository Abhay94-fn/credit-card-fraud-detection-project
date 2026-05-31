/* ═══════════════════════════════════════════════════════════════════
   Core Utilities — API calls, theme toggle, toast, auth
   ═══════════════════════════════════════════════════════════════════ */
const API_BASE = '/api';

// ── API Helper ──────────────────────────────────────────────────────
async function apiCall(endpoint, options = {}) {
  const token = localStorage.getItem('token');
  const headers = { 'Content-Type': 'application/json', ...options.headers };
  if (token) headers['Authorization'] = `Bearer ${token}`;

  // Don't set content-type for FormData
  if (options.body instanceof FormData) delete headers['Content-Type'];

  const resp = await fetch(`${API_BASE}${endpoint}`, { ...options, headers });
  if (resp.status === 401) { localStorage.removeItem('token'); }
  return resp;
}

// ── Theme Toggle ────────────────────────────────────────────────────
function initTheme() {
  const saved = localStorage.getItem('theme') || 'dark';
  document.documentElement.setAttribute('data-theme', saved);
  updateThemeIcon(saved);
}

function toggleTheme() {
  const current = document.documentElement.getAttribute('data-theme');
  const next = current === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  localStorage.setItem('theme', next);
  updateThemeIcon(next);
}

function updateThemeIcon(theme) {
  const btn = document.getElementById('themeToggle');
  if (btn) btn.innerHTML = theme === 'dark'
    ? '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="5"/><path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/></svg>'
    : '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.79A9 9 0 1111.21 3 7 7 0 0021 12.79z"/></svg>';
}

// ── Toast Notifications ─────────────────────────────────────────────
function showToast(message, type = 'info', duration = 4000) {
  let container = document.querySelector('.toast-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
  }
  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `<span>${message}</span>`;
  container.appendChild(toast);
  setTimeout(() => { toast.style.opacity = '0'; setTimeout(() => toast.remove(), 300); }, duration);
}

// ── Voice Alert ─────────────────────────────────────────────────────
function voiceAlert(text) {
  if ('speechSynthesis' in window && localStorage.getItem('voiceAlerts') !== 'off') {
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1.1; utterance.pitch = 0.9;
    speechSynthesis.speak(utterance);
  }
}

// ── Auth Helpers ─────────────────────────────────────────────────────
function isLoggedIn() { return !!localStorage.getItem('token'); }
function logout() { localStorage.removeItem('token'); window.location.href = '/login.html'; }

// ── Navbar Builder ──────────────────────────────────────────────────
function buildNavbar(activePage) {
  const pages = [
    { href: '/', label: 'Home', id: 'home' },
    { href: '/predict.html', label: 'Predict', id: 'predict' },
    { href: '/simulator.html', label: 'Simulator', id: 'simulator' },
    { href: '/dashboard.html', label: 'Dashboard', id: 'dashboard' },
    { href: '/history.html', label: 'History', id: 'history' },
    { href: '/insights.html', label: 'Insights', id: 'insights' },
  ];

  return `
  <nav class="navbar">
    <div class="navbar-inner">
      <a href="/" class="navbar-brand">
        <div class="logo-icon">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
        </div>
        <span>FraudGuard AI</span>
      </a>
      <button class="nav-toggle" onclick="document.querySelector('.navbar-links').classList.toggle('open')">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 12h18M3 6h18M3 18h18"/></svg>
      </button>
      <div class="navbar-links">
        ${pages.map(p => `<a href="${p.href}" class="${activePage === p.id ? 'active' : ''}">${p.label}</a>`).join('')}
      </div>
      <div class="navbar-actions">
        ${isLoggedIn()
          ? '<button class="btn btn-sm btn-outline" onclick="logout()">Logout</button>'
          : '<a href="/login.html" class="btn btn-sm btn-primary">Admin Login</a>'
        }
        <button class="theme-toggle" id="themeToggle" onclick="toggleTheme()"></button>
      </div>
    </div>
  </nav>`;
}

// ── Risk Color Helper ───────────────────────────────────────────────
function getRiskClass(score) {
  if (score >= 70) return 'high';
  if (score >= 40) return 'medium';
  return 'low';
}
function getRiskColor(score) {
  if (score >= 70) return 'var(--accent-red)';
  if (score >= 40) return 'var(--accent-orange)';
  return 'var(--accent-green)';
}
function getNeonClass(score) {
  if (score >= 70) return 'neon-red';
  if (score >= 40) return 'neon-orange';
  return 'neon-green';
}

// ── Format Helpers ──────────────────────────────────────────────────
function formatTime(iso) {
  if (!iso) return '\u2014';
  const d = new Date(iso);
  return d.toLocaleString();
}

// ── Init ────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', initTheme);
