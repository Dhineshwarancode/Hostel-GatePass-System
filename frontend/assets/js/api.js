/* ═══════════════════════════════════════════════════════════
   api.js — Axios setup + API helpers
   ═══════════════════════════════════════════════════════════ */

const API_BASE = `${window.location.protocol}//${window.location.hostname}:8000/api`;

/* ── Axios Instance ─────────────────────────────────────────── */
const api = axios.create({ baseURL: API_BASE });

// Attach JWT token to every request
api.interceptors.request.use(config => {
  const token = localStorage.getItem('access_token');
  if (token) config.headers['Authorization'] = `Bearer ${token}`;
  return config;
});

// Handle 401 → refresh or redirect to login
api.interceptors.response.use(
  response => response,
  async error => {
    const originalRequest = error.config;
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      const accessToken = localStorage.getItem('access_token');
      const refreshToken = localStorage.getItem('refresh_token');
      if (accessToken && refreshToken) {
        try {
          const res = await axios.post(`${API_BASE}/token/refresh/`, { refresh: refreshToken });
          const newAccess = res.data.access;
          localStorage.setItem('access_token', newAccess);
          originalRequest.headers['Authorization'] = `Bearer ${newAccess}`;
          return api(originalRequest);
        } catch (refreshError) {
          logout();
          return Promise.reject(refreshError);
        }
      } else if (accessToken || refreshToken) {
        logout();
      }
    }
    return Promise.reject(error);
  }
);

/* ── Auth ───────────────────────────────────────────────────── */
async function login(email, password) {
  const res = await axios.post(`${API_BASE}/token/`, { email, password });
  localStorage.setItem('access_token',  res.data.access);
  localStorage.setItem('refresh_token', res.data.refresh);
  const user = await getProfile(res.data.access);

  // ✅ Store user data
  localStorage.setItem('user_role', user.role);
  localStorage.setItem('user_email', user.email);
  localStorage.setItem('user_id', user.id);
  localStorage.setItem('username', user.username);
  sessionStorage.setItem('flash_success', 'Successfully logged in.');

  return user;
}

async function getProfile(token) {
  const res = await axios.get(`${API_BASE}/auth/me/`, {
    headers: {
      Authorization: `Bearer ${token}`
    }
  });
  return res.data;
}

function logout() {
  sessionStorage.setItem('flash_success', 'Successfully logged out.');
  localStorage.clear();
  window.location.href = '../home.html';
}

function getRole()  { return localStorage.getItem('user_role'); }
function getEmail() { return localStorage.getItem('user_email'); }
function getUsername() { return localStorage.getItem('username'); }
function isLoggedIn() { return !!localStorage.getItem('access_token'); }

function guardRoute(expectedRole) {
  if (!isLoggedIn()) { window.location.href = '../login.html'; return false; }
  const role = getRole();
  if (expectedRole && role !== expectedRole) {
    const redirectMap = {
      STUDENT:  '../student/dashboard.html',
      WARDEN:   '../warden/dashboard.html',
      SECURITY: '../security/dashboard.html',
    };
    window.location.href = redirectMap[role] || '../login.html';
    return false;
  }
  return true;
}

/* ── Gatepass APIs ──────────────────────────────────────────── */
const GatepassAPI = {
  create:  data       => api.post('/gatepass/create/', data),
  myList:  ()         => api.get('/gatepass/my/'),
  history: (status)   => api.get('/gatepass/history/', { params: status ? { status } : {} }),
  detail:  id         => api.get(`/gatepass/${id}/`),
  qrcode:  id         => api.get(`/gatepass/qrcode/${id}/`),
  pdfUrl:  id         => `${API_BASE}/gatepass/pdf/${id}/`,
};

/* ── Student APIs ───────────────────────────────────────────── */
const StudentAPI = {
  dashboard: () => api.get('/student/dashboard/'),
  profile:   () => api.get('/student/profile/'),
};

/* ── Warden APIs ────────────────────────────────────────────── */
const WardenAPI = {
  dashboard:     ()         => api.get('/warden/dashboard/'),
  allRequests:   (status)   => api.get('/warden/requests/', { params: status ? { status } : {} }),
  requestDetail: id         => api.get(`/warden/request/${id}/`),
  studentDetail: id         => api.get(`/warden/student/${id}/`),
  approve:       (id, data) => api.post(`/warden/approve/${id}/`, data || {}),
  reject:        (id, data) => api.post(`/warden/reject/${id}/`, data || {}),
};

/* ── Security APIs ──────────────────────────────────────────── */
const SecurityAPI = {
  scan: data => api.post('/security/scan/', data),
  logs: ()   => api.get('/security/logs/'),
};

/* ── Chatbot API ────────────────────────────────────────────── */
const ChatbotAPI = {
  send: payload => api.post('/chatbot/', payload),
};

/* ── Notification APIs ──────────────────────────────────────── */
const NotifyAPI = {
  email:     data => api.post('/notify/email/', data),
  whatsapp:  data => api.post('/notify/whatsapp/', data),
};

/* Complaint APIs */
const ComplaintAPI = {
  list:    params      => api.get('/complaints/', { params: params || {} }),
  detail:  id          => api.get(`/complaints/${id}/`),
  create:  data        => api.post('/complaints/', data),
  update:  (id, data)  => api.patch(`/complaints/${id}/`, data),
};
