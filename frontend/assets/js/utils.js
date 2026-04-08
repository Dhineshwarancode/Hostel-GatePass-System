/* ── Toast System ───────────────────────────────────────────── */
function ensureContainer() {
  let c = document.getElementById('toast-container');
  if (!c) { c = document.createElement('div'); c.id = 'toast-container'; document.body.appendChild(c); }
  return c;
}

function showToast(message, type = 'info', duration = 3500) {
  const container = ensureContainer();
  const icons = { success: '✅', error: '❌', info: 'ℹ️', warning: '⚠️' };
  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `
    <span class="toast-icon">${icons[type] || 'ℹ️'}</span>
    <span class="toast-msg">${message}</span>
  `;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.animation = 'fadeOut 0.3s ease forwards';
    setTimeout(() => toast.remove(), 320);
  }, duration);
}

const Toast = {
  success: msg => showToast(msg, 'success'),
  error:   msg => showToast(msg, 'error'),
  info:    msg => showToast(msg, 'info'),
  warn:    msg => showToast(msg, 'warning'),
};

/* ── Sidebar toggle for mobile ──────────────────────────────── */
function initSidebar() {
  const toggle   = document.getElementById('menu-toggle');
  const sidebar  = document.getElementById('sidebar');
  const overlay  = document.getElementById('sidebar-overlay');

  if (!toggle || !sidebar) return;

  toggle.addEventListener('click', () => {
    sidebar.classList.toggle('open');
    overlay && overlay.classList.toggle('open');
  });
  overlay && overlay.addEventListener('click', () => {
    sidebar.classList.remove('open');
    overlay.classList.remove('open');
  });
}

/* ── Set active nav item ────────────────────────────────────── */
function setActiveNav() {
  const path = window.location.pathname.split('/').pop() || 'index.html';
  const search = window.location.search;
  const currentFull = path + search;

  let bestMatch = null;
  let maxScore = -1;

  document.querySelectorAll('.nav-item').forEach(item => {
    item.classList.remove('active');
    const href = item.getAttribute('href') || '';
    
    if (href === currentFull) {
      bestMatch = item;
      maxScore = 999;
    } else if (currentFull.startsWith(href) && !href.includes('?') && href.length > maxScore) {
      bestMatch = item;
      maxScore = href.length;
    }
  });

  if (bestMatch) bestMatch.classList.add('active');
}

/* ── Render user info in sidebar ────────────────────────────── */
function renderUserInfo() {
  const emailEl = document.getElementById('sidebar-email');
  const roleEl  = document.getElementById('sidebar-role');
  const initEl  = document.getElementById('sidebar-initials');

  const email    = getEmail() || '';
  const role     = getRole()  || '';
  const username = getUsername() || email.split('@')[0];
  const initials = username.slice(0, 2).toUpperCase();

  if (emailEl)   emailEl.textContent = username;
  if (roleEl)    roleEl.textContent  = role;
  if (initEl)    initEl.textContent  = initials;
}

/* ── Format date ────────────────────────────────────────────── */
function fmtDate(dateStr) {
  if (!dateStr) return '—';
  const d = new Date(dateStr);
  return d.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
}

function fmtTime(timeStr) {
  if (!timeStr) return '—';
  const [h, m] = timeStr.split(':');
  const hr = parseInt(h);
  return `${hr > 12 ? hr - 12 : hr || 12}:${m} ${hr >= 12 ? 'PM' : 'AM'}`;
}

/* ── Status badge HTML ──────────────────────────────────────── */
function statusBadge(status) {
  const s = (status || '').toUpperCase();
  const map = {
    APPROVED: 'badge-approved', PENDING: 'badge-pending', REJECTED: 'badge-rejected',
    IN_PROGRESS: 'badge-progress', RESOLVED: 'badge-resolved',
    VALID: 'badge-valid', INVALID: 'badge-invalid', EXPIRED: 'badge-expired',
  };
  return `<span class="badge ${map[s] || 'badge-pending'}">${s}</span>`;
}

function titleCaseStatus(status) {
  return (status || '')
    .toLowerCase()
    .split('_')
    .filter(Boolean)
    .map(part => part.charAt(0).toUpperCase() + part.slice(1))
    .join(' ');
}

/* ── Error message from Axios error ────────────────────────── */
function axiosErr(e) {
  if (e.response?.data) {
    const d = e.response.data;
    if (typeof d === 'string') return d;
    if (d.detail)  return d.detail;
    if (d.error)   return d.error;
    const first = Object.values(d)[0];
    if (Array.isArray(first)) return first[0];
    return JSON.stringify(d);
  }
  return e.message || 'An unexpected error occurred.';
}

function consumeFlashMessage() {
  const success = sessionStorage.getItem('flash_success');
  if (success) {
    sessionStorage.removeItem('flash_success');
    Toast.success(success);
  }
}

/* ── Theme Toggling ─────────────────────────────────────────── */
function initTheme() {
  const saved = localStorage.getItem('theme');
  const prefersLight = window.matchMedia('(prefers-color-scheme: light)').matches;
  const theme = saved || (prefersLight ? 'light' : 'dark');
  document.documentElement.setAttribute('data-theme', theme);
  updateThemeIcons(theme);
}

function toggleTheme() {
  const current = document.documentElement.getAttribute('data-theme') || 'dark';
  const next = current === 'light' ? 'dark' : 'light';
  document.documentElement.setAttribute('data-theme', next);
  localStorage.setItem('theme', next);
  updateThemeIcons(next);
}

function updateThemeIcons(theme) {
  // If light, show moon (to switch to dark). If dark, show sun (to switch to light)
  const iconSvg = theme === 'light' 
    ? '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path></svg>'
    : '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="5"></circle><line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line><line x1="1" y1="12" x2="3" y2="12"></line><line x1="21" y1="12" x2="23" y2="12"></line><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line></svg>';
  
  document.querySelectorAll('.theme-toggle').forEach(btn => {
    btn.innerHTML = iconSvg;
  });
}

function initCommonUI() {
  initTheme();
  initSidebar();
  setActiveNav();
  renderUserInfo();
  consumeFlashMessage();

  // Bind theme toggles
  document.querySelectorAll('.theme-toggle').forEach(btn => {
    btn.addEventListener('click', toggleTheme);
  });

  // Bind logout buttons
  document.querySelectorAll('[data-action="logout"]').forEach(el => {
    el.addEventListener('click', logout);
  });
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initCommonUI);
} else {
  initCommonUI();
}
