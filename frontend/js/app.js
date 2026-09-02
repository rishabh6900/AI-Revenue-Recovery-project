/**
 * Ai Revenue Recovery Main Application Coordinator
 */

class App {
  constructor() {
    this.dashboard = new DashboardController();
    this.pipeline = new PipelineController();
    this.policyEditor = new PolicyEditorController();
    this.voiceStudio = new VoiceStudioController();
    this.simulator = new SimulatorController();
    this.auditLedger = new AuditLedgerController();
  }

  async init() {
    this.initHeaderClock();
    this.initNavigation();
    this.initModals();

    // Initialize individual module controllers
    this.dashboard.init();
    await this.pipeline.init();
    await this.policyEditor.init();
    await this.voiceStudio.init();
    this.simulator.init();
    this.auditLedger.init();

    if (window.lucide) {
      window.lucide.createIcons();
    }
  }

  initHeaderClock() {
    const clockEl = document.getElementById('header-ist-clock');
    const dndEl = document.getElementById('header-dnd-status');

    const updateTime = () => {
      // Calculate IST time (UTC + 5:30)
      const now = new Date();
      const utcTime = now.getTime() + (now.getTimezoneOffset() * 60000);
      const istTime = new Date(utcTime + (3600000 * 5.5));

      const hours = istTime.getHours();
      const minutes = istTime.getMinutes();
      const seconds = istTime.getSeconds();

      const pad = (n) => n.toString().padStart(2, '0');
      const timeStr = `${pad(hours)}:${pad(minutes)}:${pad(seconds)} IST`;

      if (clockEl) clockEl.innerText = timeStr;

      // Check TRAI DND Window (21:00 to 08:30 IST)
      const isDnd = (hours >= 21 || hours < 8 || (hours === 8 && minutes < 30));
      if (dndEl) {
        if (isDnd) {
          dndEl.innerHTML = `<span class="dot dot-amber amber-beacon"></span> DND (Night Hold)`;
          dndEl.className = 'hud-item amber-glow';
        } else {
          dndEl.innerHTML = `<span class="dot dot-emerald pulse-emerald"></span> Window Clear`;
          dndEl.className = 'hud-item';
        }
      }
    };

    updateTime();
    setInterval(updateTime, 1000);
  }

  initNavigation() {
    const tabs = document.querySelectorAll('.tab-btn');
    tabs.forEach(tab => {
      tab.addEventListener('click', () => {
        const targetId = tab.dataset.tab;
        
        // Update active tab button
        tabs.forEach(t => t.classList.remove('active'));
        tab.classList.add('active');

        // Update active tab pane
        document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
        const activePane = document.getElementById(targetId);
        if (activePane) {
          activePane.classList.add('active');
        }

        // Trigger module specific refresh on tab switch
        if (targetId === 'tab-dashboard') {
          this.dashboard.loadMetrics();
          this.dashboard.loadRecentActivity();
        } else if (targetId === 'tab-policy') {
          this.policyEditor.loadPolicies();
        } else if (targetId === 'tab-audit') {
          this.auditLedger.loadLogs();
        }

        if (window.lucide) window.lucide.createIcons();
      });
    });
  }

  initModals() {
    // Close modal handlers
    document.querySelectorAll('.modal-close-btn, .modal-backdrop').forEach(el => {
      el.addEventListener('click', (e) => {
        if (e.target === el) {
          document.querySelectorAll('.modal-backdrop').forEach(m => m.classList.remove('open'));
        }
      });
    });
  }

  showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    let iconName = 'info';
    if (type === 'success') iconName = 'check-circle';
    if (type === 'warning') iconName = 'alert-triangle';
    if (type === 'danger') iconName = 'x-circle';

    toast.innerHTML = `
      <i data-lucide="${iconName}" style="width:16px;height:16px;flex-shrink:0;"></i>
      <span>${escapeHtml(message)}</span>
    `;

    container.appendChild(toast);
    if (window.lucide) window.lucide.createIcons();

    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateY(10px)';
      toast.style.transition = 'all 0.3s ease-out';
      setTimeout(() => toast.remove(), 300);
    }, 3800);
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.app = new App();
  window.app.init();
});
