/* ═══════════════════════════════════════════════════════════
   sidebar.js — Render sidebar for each role
   ═══════════════════════════════════════════════════════════ */

function renderSidebar(role) {
  const menus = {
    STUDENT: [
      { icon: "📊", label: 'Dashboard',      href: 'dashboard.html' },
      { icon: "👤", label: 'My Profile',     href: 'profile.html'   },
      { icon: "➕", label: 'Request Pass',   href: 'create.html'    },
      { icon: "🗂️", label: 'My Gatepasses',  href: 'history.html'   },
      { icon: "🛠️", label: 'Register Complaint', href: 'complaints.html' },
      { icon: "🤖", label: 'AI Assistant',   href: '#chatbot', action: 'openChat' },
    ],
    WARDEN: [
      { icon: "📊", label: 'Dashboard',      href: 'dashboard.html'  },
      { icon: "📋", label: 'All Requests',   href: 'requests.html'   },
      { icon: "⏳", label: 'Pending',        href: 'requests.html?status=pending' },
      { icon: "✅", label: 'Approved',       href: 'requests.html?status=approved' },
      { icon: "❌", label: 'Rejected',       href: 'requests.html?status=rejected' },
      { icon: "🛠️", label: 'View Complaints', href: 'complaints.html' },
      { icon: "🤖", label: 'AI Assistant',   href: '#chatbot', action: 'openChat' },
    ],
    SECURITY: [
      { icon: "📡", label: 'Scan QR',        href: 'scanner.html' },
      { icon: "<i class='bx bx-list-ol'></i>", label: 'Scan Logs',      href: 'logs.html'    },
      { icon: "🤖", label: 'AI Assistant',   href: '#chatbot', action: 'openChat' },
    ],
  };

  const items = menus[role] || [];

  return `
    <aside class="sidebar" id="sidebar">
      <div class="sidebar-logo">
        <div class="logo-icon">🏫</div>
        <h2>SmartHostel</h2>
        <p>${role} Portal</p>
      </div>

      <nav class="sidebar-nav">
        <div class="nav-section-label">Navigation</div>
        ${items.map(item => `
          <a class="nav-item"
             href="${item.action ? '#' : item.href}"
             ${item.action ? `data-action="${item.action}"` : ''}
             aria-label="${item.label}">
            <span class="nav-icon">${item.icon}</span>
            <span>${item.label}</span>
          </a>
        `).join('')}
      </nav>

      <div class="sidebar-footer">
        <div class="user-card">
          <div class="user-avatar" id="sidebar-initials">--</div>
          <div class="user-info">
            <div class="user-name" id="sidebar-email">Loading…</div>
            <div class="user-role" id="sidebar-role">${role}</div>
          </div>
          <button class="btn-logout" data-action="logout" title="Logout">⏻</button>
        </div>
      </div>
    </aside>
    <div class="sidebar-overlay" id="sidebar-overlay"></div>
  `;
}

function renderTopbar(title, subtitle = '') {
  return `
    <header class="topbar">
      <div class="topbar-left">
        <button class="menu-toggle" id="menu-toggle" aria-label="Toggle menu">☰</button>
        <div>
          <div class="page-title">${title}</div>
          ${subtitle ? `<div class="page-subtitle">${subtitle}</div>` : ''}
        </div>
      </div>
      <div class="topbar-right" style="display:flex; align-items:center;">
        <span style="font-size:13px;color:var(--text-muted);" id="topbar-date"></span>
        <button class="theme-toggle" type="button" aria-label="Toggle theme"></button>
      </div>
    </header>
  `;
}

function initPage(role, title, subtitle = '') {
  const shell = document.getElementById('app-shell');
  if (!shell) return;

  shell.innerHTML = `
    ${renderSidebar(role)}
    <div class="main-content">
      ${renderTopbar(title, subtitle)}
      <main class="page-body" id="page-body"></main>
    </div>
  `;

  // Date in topbar
  const d = new Date();
  const dateEl = document.getElementById('topbar-date');
  if (dateEl) dateEl.textContent = d.toLocaleDateString('en-IN', { weekday:'short', day:'2-digit', month:'short', year:'numeric' });

  // Open chatbot action
  document.querySelectorAll('[data-action="openChat"]').forEach(el => {
    el.addEventListener('click', e => {
      e.preventDefault();
      window._chatbot?.openWindow();
    });
  });

  initSidebar();
  setActiveNav();
  renderUserInfo();
  if (typeof consumeFlashMessage === 'function') consumeFlashMessage();
  
  // Ensure the dynamically added theme-toggle binds properly if not already bound
  const newToggle = document.querySelector('.topbar-right .theme-toggle');
  if (newToggle) {
    newToggle.addEventListener('click', toggleTheme);
    if (typeof updateThemeIcons === 'function') {
      updateThemeIcons(document.documentElement.getAttribute('data-theme') || 'dark');
    }
  }
}
