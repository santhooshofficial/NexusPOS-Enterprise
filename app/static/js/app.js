// NexusPOS — Core JS

// ─── Clock ──────────────────────────────────────────────
function updateClock() {
  const el = document.getElementById('topClock');
  if (el) {
    const now = new Date();
    el.textContent = now.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  }
}
setInterval(updateClock, 1000);
updateClock();

// ─── Sidebar toggle ─────────────────────────────────────
function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
}

// ─── Notifications ───────────────────────────────────────
async function loadNotifications() {
  try {
    const res = await fetch('/api/notifications');
    const notifs = await res.json();
    const badge = document.getElementById('notifCount');
    const list = document.getElementById('notifList');
    if (notifs.length > 0) {
      badge.style.display = 'flex';
      badge.textContent = notifs.length;
      list.innerHTML = notifs.map(n => `
        <div class="notif-item" onclick="markNotifRead(${n.id})">
          <div class="notif-type">${n.type.replace('_', ' ')}</div>
          <div>${n.message}</div>
        </div>
      `).join('');
    } else {
      badge.style.display = 'none';
      list.innerHTML = '<div class="notif-empty">All caught up! ✓</div>';
    }
  } catch(e) {}
}

async function markNotifRead(id) {
  await fetch(`/api/notifications/${id}/read`, { method: 'POST' });
  loadNotifications();
}

function toggleNotifications() {
  const d = document.getElementById('notifDropdown');
  d.style.display = d.style.display === 'none' ? 'block' : 'none';
}

document.addEventListener('click', (e) => {
  const dd = document.getElementById('notifDropdown');
  if (dd && !e.target.closest('#notifBtn') && !e.target.closest('#notifDropdown')) {
    dd.style.display = 'none';
  }
});

loadNotifications();
setInterval(loadNotifications, 30000);

// ─── Toast ───────────────────────────────────────────────
function showToast(message, type = 'success', duration = 3000) {
  let container = document.getElementById('toastContainer');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toastContainer';
    document.body.appendChild(container);
  }
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  const icons = { success: '✓', error: '✗', warning: '⚠', info: 'ℹ' };
  toast.innerHTML = `<span>${icons[type] || '•'}</span><span>${message}</span>`;
  container.appendChild(toast);
  setTimeout(() => { toast.style.opacity = '0'; toast.style.transform = 'translateX(20px)'; toast.style.transition = '0.3s'; setTimeout(() => toast.remove(), 300); }, duration);
}

// ─── API helper ──────────────────────────────────────────
async function api(url, options = {}) {
  try {
    const res = await fetch(url, {
      headers: { 'Content-Type': 'application/json', ...options.headers },
      ...options
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'Request failed');
    return data;
  } catch (e) {
    showToast(e.message, 'error');
    throw e;
  }
}

// ─── Format currency ─────────────────────────────────────
function formatCurrency(n) {
  return '₹' + parseFloat(n || 0).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

// ─── Modal helpers ────────────────────────────────────────
function openModal(id) { document.getElementById(id).style.display = 'flex'; }
function closeModal(id) { document.getElementById(id).style.display = 'none'; }

// Close modal on overlay click
document.addEventListener('click', (e) => {
  if (e.target.classList.contains('modal-overlay')) {
    e.target.style.display = 'none';
  }
});
