/**
 * Ai Revenue Recovery Dashboard & KPI Controller
 */

class DashboardController {
  constructor() {
    this.channelChart = null;
    this.rootCauseChart = null;
    this.isAutoRefreshing = true;
    this.refreshTimer = null;
  }

  init() {
    this.loadMetrics();
    this.loadRecentActivity();
    this.loadIntegrationStatus();
    this.initCharts();
    
    // Refresh interval every 8 seconds
    this.refreshTimer = setInterval(() => {
      if (this.isAutoRefreshing && document.visibilityState === 'visible') {
        this.loadMetrics(false);
        this.loadRecentActivity(false);
        this.loadIntegrationStatus(false);
      }
    }, 8000);
  }

  formatINR(amount) {
    if (isNaN(amount) || amount === null) return '₹0.00';
    return '₹' + Number(amount).toLocaleString('en-IN', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    });
  }

  async loadMetrics(showToasts = false) {
    try {
      const summary = await ApiClient.fetchMetrics();
      this.updateKpiCards(summary);
      this.updateCharts(summary);
    } catch (err) {
      console.warn('Could not load live metrics from backend:', err);
    }
  }

  updateKpiCards(summary) {
    const atRiskEl = document.getElementById('kpi-at-risk');
    const recoveredEl = document.getElementById('kpi-recovered');
    const rateEl = document.getElementById('kpi-rate');
    const roiEl = document.getElementById('kpi-roi');
    const mttrEl = document.getElementById('kpi-mttr');
    const ptpEl = document.getElementById('kpi-ptp');
    const suppressedEl = document.getElementById('kpi-suppressed');

    if (atRiskEl) atRiskEl.innerText = this.formatINR(summary.total_revenue_at_risk);
    if (recoveredEl) recoveredEl.innerText = this.formatINR(summary.total_revenue_recovered);
    if (rateEl) rateEl.innerText = `${(summary.gross_recovery_rate_pct || 0).toFixed(1)}%`;
    if (roiEl) roiEl.innerText = `${(summary.net_recovery_roi_multiple || 0).toFixed(1)}x`;
    if (mttrEl) mttrEl.innerText = `${summary.mttr_minutes || 14.2}m`;
    if (ptpEl) ptpEl.innerText = (summary.active_ptp_count || 0).toLocaleString();
    if (suppressedEl) suppressedEl.innerText = (summary.suppressed_events_count || 0).toLocaleString();

    // Tier 0/1/2 Sub-values
    const t0El = document.getElementById('kpi-tier-0-val');
    const t1El = document.getElementById('kpi-tier-1-val');
    const t2El = document.getElementById('kpi-tier-2-val');

    if (t0El) t0El.innerText = this.formatINR(summary.tier_0_recovered);
    if (t1El) t1El.innerText = this.formatINR(summary.tier_1_recovered);
    if (t2El) t2El.innerText = this.formatINR(summary.tier_2_recovered);
  }

  initCharts() {
    const channelCanvas = document.getElementById('chart-channel-roi');
    const rootCauseCanvas = document.getElementById('chart-root-causes');

    if (channelCanvas && typeof Chart !== 'undefined') {
      const ctx = channelCanvas.getContext('2d');
      this.channelChart = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: ['Tier 0: Silent Retry (₹0 Cost)', 'Tier 1: 1-Click Pay Link', 'Tier 2: Hinglish Voice AI'],
          datasets: [
            {
              label: 'Revenue Recovered (₹)',
              data: [0, 0, 0],
              backgroundColor: ['rgba(16, 185, 129, 0.75)', 'rgba(99, 102, 241, 0.75)', 'rgba(139, 92, 246, 0.75)'],
              borderColor: ['#10b981', '#6366f1', '#8b5cf6'],
              borderWidth: 1.5,
              borderRadius: 6,
              yAxisID: 'y'
            },
            {
              label: 'Outreach Cost (₹)',
              data: [0, 0, 0],
              backgroundColor: 'rgba(244, 63, 94, 0.5)',
              borderColor: '#f43f5e',
              borderWidth: 1.5,
              borderRadius: 6,
              yAxisID: 'y'
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              labels: { color: '#94a3b8', font: { family: 'Inter', size: 11 } }
            },
            tooltip: {
              callbacks: {
                label: (context) => `${context.dataset.label}: ₹${context.raw.toLocaleString('en-IN')}`
              }
            }
          },
          scales: {
            x: {
              grid: { color: 'rgba(255, 255, 255, 0.05)' },
              ticks: { color: '#94a3b8', font: { family: 'Inter', size: 10 } }
            },
            y: {
              grid: { color: 'rgba(255, 255, 255, 0.05)' },
              ticks: {
                color: '#94a3b8',
                callback: (val) => `₹${val >= 100000 ? (val/100000).toFixed(1) + 'L' : val.toLocaleString()}`
              }
            }
          }
        }
      });
    }

    if (rootCauseCanvas && typeof Chart !== 'undefined') {
      const ctx = rootCauseCanvas.getContext('2d');
      this.rootCauseChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: ['Bank Outage', '3DS Auth Drop', 'Insufficient Funds', 'Cart Drop-off', 'B2B Overdue'],
          datasets: [{
            data: [35, 25, 20, 12, 8],
            backgroundColor: [
              '#10b981',
              '#6366f1',
              '#f59e0b',
              '#06b6d4',
              '#8b5cf6'
            ],
            borderColor: '#0d121f',
            borderWidth: 2,
            hoverOffset: 6
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              position: 'right',
              labels: { color: '#94a3b8', font: { family: 'Inter', size: 11 }, boxWidth: 12 }
            }
          },
          cutout: '68%'
        }
      });
    }
  }

  updateCharts(summary) {
    if (this.channelChart) {
      const t0 = summary.tier_0_recovered || 0;
      const t1 = summary.tier_1_recovered || 0;
      const t2 = summary.tier_2_recovered || 0;
      const cost = summary.total_outreach_cost || 0;

      this.channelChart.data.datasets[0].data = [t0, t1, t2];
      this.channelChart.data.datasets[1].data = [0, cost * 0.45, cost * 0.55];
      this.channelChart.update();
    }

    if (this.rootCauseChart && summary.root_cause_breakdown) {
      const labels = Object.keys(summary.root_cause_breakdown);
      const data = Object.values(summary.root_cause_breakdown);
      if (labels.length > 0) {
        this.rootCauseChart.data.labels = labels.map(l => l.replace(/_/g, ' '));
        this.rootCauseChart.data.datasets[0].data = data;
        this.rootCauseChart.update();
      }
    }
  }


  async loadIntegrationStatus(showToasts = false) {
    try {
      const health = await ApiClient.fetchHealth();
      this.renderIntegrationStatus(health.integrations || {});
    } catch (err) {
      console.warn('Could not load integration status:', err);
      this.renderIntegrationStatus({ mode: 'offline' });
    }
  }

  renderIntegrationStatus(integrations) {
    const mode = (integrations.mode || 'simulation').toUpperCase();
    const modeBadge = document.getElementById('integration-mode-badge');
    const summary = document.getElementById('integration-mode-summary');
    const grid = document.getElementById('integration-status-grid');
    const header = document.getElementById('header-integration-status');

    const badgeClass = mode === 'LIVE' ? 'badge-emerald' : (mode === 'HYBRID' ? 'badge-amber' : 'badge-subtle');
    const dotClass = mode === 'LIVE' ? 'dot-emerald' : (mode === 'HYBRID' ? 'dot-amber' : 'dot-cyan');

    if (modeBadge) {
      modeBadge.className = `badge ${badgeClass}`;
      modeBadge.innerText = mode;
    }

    if (summary) {
      const configuredCount = [
        integrations.payment_link_configured,
        integrations.message_configured,
        integrations.voice_configured,
        integrations.retry_webhook_configured
      ].filter(Boolean).length;
      summary.innerText = mode === 'SIMULATION'
        ? 'Provider calls are disabled; the UI is using demo-safe simulated dispatch.'
        : `${configuredCount}/4 provider surfaces configured for ${mode.toLowerCase()} execution.`;
    }

    if (header) {
      header.innerHTML = `
        <span class="dot ${dotClass}"></span>
        <span class="hud-label">Mode</span>
        <span class="hud-val">${mode}</span>
      `;
    }

    if (grid) {
      const items = [
        ['Payment Links', integrations.payment_link_provider || 'simulation', integrations.payment_link_configured],
        ['Messaging', integrations.message_provider || 'simulation', integrations.message_configured],
        ['Voice', integrations.voice_provider || 'simulation', integrations.voice_configured],
        ['Tier 0 Retry', 'webhook', integrations.retry_webhook_configured]
      ];

      grid.innerHTML = items.map(([label, provider, configured]) => {
        const state = mode === 'SIMULATION' ? 'simulation' : (configured ? provider : `${provider} missing config`);
        const color = mode === 'SIMULATION'
          ? 'var(--accent-cyan-light)'
          : (configured ? 'var(--accent-success-light)' : 'var(--accent-warning-light)');
        return `
          <div class="integration-status-card">
            <span>${escapeHtml(label)}</span>
            <strong style="color:${color};">${escapeHtml(state)}</strong>
          </div>
        `;
      }).join('');
    }
  }

  async loadRecentActivity(showLoading = false) {
    try {
      const logs = await ApiClient.fetchAuditLogs(8, 0);
      const container = document.getElementById('dashboard-ticker-feed');
      if (!container) return;

      if (!logs || logs.length === 0) {
        container.innerHTML = `
          <div class="empty-state" style="padding: 2rem; text-align: center; color: var(--text-muted);">
            <p>No recovery events yet. Trigger a scenario from the <strong>Pipeline Studio</strong> tab.</p>
          </div>
        `;
        return;
      }

      container.innerHTML = logs.map(entry => {
        const isRecovered = entry.status === 'RECOVERED' || entry.amount_recovered > 0;
        const isProviderCallback = entry.event_source === 'PAYMENT_PROVIDER_WEBHOOK';
        const badgeClass = isRecovered ? 'badge-emerald' : (entry.status === 'SUPPRESSED' ? 'badge-rose' : 'badge-amber');
        const iconColor = isProviderCallback ? 'var(--accent-cyan)' : (isRecovered ? 'var(--accent-success)' : 'var(--accent-primary)');
        const icon = isProviderCallback ? 'badge-check' : (isRecovered ? 'check-circle' : 'zap');
        const title = isProviderCallback ? 'Provider Payment Confirmed' : escapeHtml(entry.customer_name);
        const desc = isProviderCallback ? `${escapeHtml(entry.channel_used)} callback closed attribution` : escapeHtml(entry.root_cause);

        return `
          <div class="ticker-item">
            <div class="ticker-icon" style="background: rgba(255,255,255,0.03); color: ${iconColor};">
              <i data-lucide="${icon}" style="width: 16px; height: 16px;"></i>
            </div>
            <div class="ticker-content">
              <div class="ticker-title-row">
                <span class="ticker-name">${title}</span>
                <span class="ticker-time">${new Date(entry.timestamp).toLocaleTimeString()}</span>
              </div>
              <div class="ticker-desc">
                <span>${desc}</span> - 
                <span class="badge ${badgeClass}" style="font-size: 0.65rem; padding: 0.05rem 0.35rem;">${entry.channel_used}</span>
              </div>
            </div>
            <div style="text-align: right;">
              <div class="ticker-amount">${this.formatINR(entry.amount_recovered > 0 ? entry.amount_recovered : entry.amount_at_risk)}</div>
              <span style="font-size: 0.68rem; color: ${isRecovered ? 'var(--accent-success-light)' : 'var(--text-muted)'}; font-weight: 600;">
                ${entry.status}
              </span>
            </div>
          </div>
        `;
      }).join('');

      if (window.lucide) {
        window.lucide.createIcons();
      }
    } catch (err) {
      console.warn('Could not load activity feed:', err);
    }
  }
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str).replace(/[&<>"']/g, function(m) {
    return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m];
  });
}

window.DashboardController = DashboardController;
