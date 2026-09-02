/**
 * Ai Revenue Recovery Cryptographic Audit Ledger Controller
 */

class AuditLedgerController {
  constructor() {
    this.entries = [];
    this.currentFilter = 'ALL';
    this.searchQuery = '';
    this.limit = 50;
    this.offset = 0;
  }

  init() {
    this.loadLogs();
    this.bindEvents();
  }

  bindEvents() {
    const searchInput = document.getElementById('ledger-search-input');
    if (searchInput) {
      let debounceTimer;
      searchInput.addEventListener('input', (e) => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
          this.searchQuery = e.target.value.trim();
          this.loadLogs();
        }, 300);
      });
    }

    document.querySelectorAll('.ledger-filter-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        document.querySelectorAll('.ledger-filter-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        this.currentFilter = btn.dataset.status;
        this.loadLogs();
      });
    });

    const resetBtn = document.getElementById('btn-reset-ledger-modal');
    if (resetBtn) {
      resetBtn.addEventListener('click', async () => {
        if (confirm('Are you sure you want to reset the central audit ledger?')) {
          await ApiClient.resetAuditLedger();
          this.loadLogs();
          if (window.app) {
            window.app.showToast('Audit ledger has been reset.', 'info');
            if (window.app.dashboard) window.app.dashboard.loadMetrics();
          }
        }
      });
    }
  }

  async loadLogs() {
    try {
      this.entries = await ApiClient.fetchAuditLogs(
        this.limit,
        this.offset,
        this.currentFilter === 'ALL' ? null : this.currentFilter,
        this.searchQuery || null
      );
      this.renderTable();
    } catch (err) {
      console.warn('Could not load audit logs:', err);
    }
  }

  renderTable() {
    const tbody = document.getElementById('audit-table-body');
    if (!tbody) return;

    if (!this.entries || this.entries.length === 0) {
      tbody.innerHTML = `
        <tr>
          <td colspan="7" style="text-align:center; padding: 2.5rem; color:var(--text-muted);">
            No audit ledger entries found matching criteria.
          </td>
        </tr>
      `;
      return;
    }

    const formatINR = (amt) => '₹' + Number(amt).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

    tbody.innerHTML = this.entries.map((entry, idx) => {
      const isRecovered = entry.status === 'RECOVERED' || entry.amount_recovered > 0;
      const isProviderCallback = entry.event_source === 'PAYMENT_PROVIDER_WEBHOOK';
      const sourceBadge = isProviderCallback ? '<span class="badge badge-cyan" style="font-size:0.62rem; padding:0.05rem 0.35rem;">Provider Callback</span>' : '';
      const statusBadge = isRecovered ? 'badge-emerald' : (
        entry.status === 'SUPPRESSED' ? 'badge-rose' : 'badge-amber'
      );

      const hashPreview = entry.audit_hash ? `${entry.audit_hash.substring(0, 12)}...` : '0000...';

      return `
        <tr data-index="${idx}">
          <td class="mono" style="font-size:0.75rem;">${entry.event_id}</td>
          <td>
            <div style="font-weight:600;">${escapeHtml(entry.customer_name)}</div>
            <div style="font-size:0.7rem; color:var(--text-muted);">${escapeHtml(entry.event_source)}</div>
            ${sourceBadge}
          </td>
          <td>
            <div style="color:var(--text-primary); font-size:0.78rem;">${escapeHtml(entry.root_cause)}</div>
            <div style="font-size:0.7rem; color:var(--accent-primary-light); font-family:var(--font-mono);">${entry.matched_policy_id}</div>
          </td>
          <td><span class="badge ${isProviderCallback ? 'badge-cyan' : 'badge-subtle'}" style="font-size:0.7rem;">${entry.channel_used}</span></td>
          <td>
            <div class="mono" style="font-weight:700; color:${isRecovered ? 'var(--accent-success-light)' : 'var(--text-secondary)'};">
              ${isRecovered ? formatINR(entry.amount_recovered) : formatINR(entry.amount_at_risk)}
            </div>
            <div style="font-size:0.68rem; color:var(--text-muted);">Cost: ₹${(entry.cost_inr || 0).toFixed(2)}</div>
          </td>
          <td><span class="badge ${statusBadge}">${entry.status}</span></td>
          <td>
            <div style="display:flex; align-items:center; gap:0.4rem;">
              <span class="mono" style="font-size:0.7rem; color:var(--accent-primary-light);">${hashPreview}</span>
              <button class="btn btn-outline btn-sm btn-icon btn-view-audit-detail" data-index="${idx}" title="Inspect Cryptographic Entry">
                <i data-lucide="eye" style="width:12px;height:12px;"></i>
              </button>
            </div>
          </td>
        </tr>
      `;
    }).join('');

    tbody.querySelectorAll('.btn-view-audit-detail').forEach(btn => {
      btn.addEventListener('click', () => {
        const idx = parseInt(btn.dataset.index, 10);
        this.openDetailModal(this.entries[idx]);
      });
    });

    if (window.lucide) window.lucide.createIcons();
  }

  openDetailModal(entry) {
    if (!entry) return;
    const modal = document.getElementById('audit-detail-modal');
    const content = document.getElementById('audit-modal-content');
    if (!modal || !content) return;

    content.innerHTML = `
      <div style="display:flex; flex-direction:column; gap:1.25rem;">
        <div style="background:rgba(0,0,0,0.4); padding:1rem; border-radius:var(--radius-md); border:1px solid var(--border-subtle);">
          <div style="font-size:0.7rem; text-transform:uppercase; color:var(--text-muted); margin-bottom:0.25rem;">SHA-256 Cryptographic Block Hash</div>
          <div class="mono" style="font-size:0.78rem; word-break:break-all; color:var(--accent-success-light);">${entry.audit_hash}</div>
        </div>

        <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.75rem; font-size:0.8rem;">
          <div><span style="color:var(--text-muted);">Event ID:</span> <span class="mono">${entry.event_id}</span></div>
          <div><span style="color:var(--text-muted);">Source:</span> <span>${entry.event_source}</span></div>
          ${entry.event_source === 'PAYMENT_PROVIDER_WEBHOOK' ? '<div><span style="color:var(--text-muted);">Callback:</span> <span class="badge badge-cyan">Provider Confirmed</span></div>' : ''}
          <div><span style="color:var(--text-muted);">Customer:</span> <span>${escapeHtml(entry.customer_name)}</span></div>
          <div><span style="color:var(--text-muted);">Matched Policy:</span> <span class="mono">${entry.matched_policy_id}</span></div>
          <div><span style="color:var(--text-muted);">Channel:</span> <span>${entry.channel_used}</span></div>
          <div><span style="color:var(--text-muted);">Attribution:</span> <span class="badge badge-indigo">${entry.attribution_tier}</span></div>
          <div><span style="color:var(--text-muted);">Amount At Risk:</span> <span class="mono">₹${Number(entry.amount_at_risk).toFixed(2)}</span></div>
          <div><span style="color:var(--text-muted);">Amount Recovered:</span> <span class="mono" style="color:var(--accent-success-light); font-weight:700;">₹${Number(entry.amount_recovered).toFixed(2)}</span></div>
        </div>

        ${entry.execution_log && entry.execution_log.length > 0 ? `
          <div>
            <div style="font-size:0.75rem; font-weight:700; color:var(--text-secondary); margin-bottom:0.5rem; text-transform:uppercase;">Execution Trace Log</div>
            <div style="background:rgba(0,0,0,0.5); padding:0.85rem; border-radius:var(--radius-md); font-family:var(--font-mono); font-size:0.72rem; max-height:180px; overflow-y:auto; line-height:1.4;">
              ${entry.execution_log.map(l => `<div style="margin-bottom:0.25rem; color:var(--text-secondary);">${escapeHtml(l)}</div>`).join('')}
            </div>
          </div>
        ` : ''}
      </div>
    `;

    modal.classList.add('open');
  }
}

window.AuditLedgerController = AuditLedgerController;
