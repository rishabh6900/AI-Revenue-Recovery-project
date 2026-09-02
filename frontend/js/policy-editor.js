/**
 * Ai Revenue Recovery Policy Matrix & Guardrail Editor Controller
 */

class PolicyEditorController {
  constructor() {
    this.policies = [];
  }

  async init() {
    await this.loadPolicies();
    await this.loadGuardrailsStatus();
    this.bindEvents();
  }

  async loadPolicies() {
    try {
      this.policies = await ApiClient.fetchPolicies();
      this.renderTable();
    } catch (err) {
      console.warn('Could not load policy table:', err);
    }
  }

  async loadGuardrailsStatus() {
    try {
      const status = await ApiClient.fetchGuardrailsStatus();
      const istTimeEl = document.getElementById('policy-ist-time');
      const dndStatusEl = document.getElementById('policy-dnd-badge');
      const dndReleaseEl = document.getElementById('policy-dnd-release');

      if (istTimeEl) istTimeEl.innerText = status.current_ist_time;
      if (dndStatusEl) {
        if (status.trai_dnd_active) {
          dndStatusEl.className = 'badge badge-amber';
          dndStatusEl.innerText = 'DND ACTIVE (21:00 - 08:30 IST)';
        } else {
          dndStatusEl.className = 'badge badge-emerald';
          dndStatusEl.innerText = 'REGULATORY WINDOW CLEAR';
        }
      }
      if (dndReleaseEl && status.next_allowed_release_time) {
        dndReleaseEl.innerText = new Date(status.next_allowed_release_time).toLocaleTimeString();
      }
    } catch (err) {
      console.warn('Could not load guardrail status:', err);
    }
  }

  renderTable() {
    const tbody = document.getElementById('policy-table-body');
    if (!tbody) return;

    tbody.innerHTML = this.policies.map(p => {
      const isHalt = p.primary_action === 'SUPPRESS_HALT';
      const channelBadge = isHalt ? 'badge-rose' : (
        p.channel_tier.includes('TIER_0') ? 'badge-emerald' : (
          p.channel_tier.includes('TIER_1') ? 'badge-indigo' : 'badge-violet'
        )
      );

      return `
        <tr data-policy-id="${p.policy_id}">
          <td class="mono" style="font-weight:700; color:var(--accent-primary-light);">${p.policy_id}</td>
          <td>
            <div style="font-weight:600;">${escapeHtml(p.name)}</div>
            <div style="font-size:0.7rem; color:var(--text-muted);">${escapeHtml(p.trigger_category)}</div>
          </td>
          <td><span class="badge ${channelBadge}">${p.channel_tier}</span></td>
          <td>
            <input type="number" class="cell-input" data-field="cooldown_minutes" value="${p.cooldown_minutes}" min="0" max="10080" />
            <span style="font-size:0.7rem; color:var(--text-muted);">min</span>
          </td>
          <td>
            <input type="number" class="cell-input" data-field="max_attempts" value="${p.max_attempts}" min="0" max="10" />
          </td>
          <td>
            <input type="number" class="cell-input" data-field="discount_allowed_pct" value="${p.discount_allowed_pct}" min="0" max="50" step="0.5" />
            <span style="font-size:0.7rem; color:var(--text-muted);">%</span>
          </td>
          <td>
            <span style="font-size:0.75rem; color:var(--text-secondary);">${escapeHtml(p.stop_condition)}</span>
          </td>
          <td>
            <button class="btn btn-outline btn-sm btn-save-policy" data-id="${p.policy_id}">
              <i data-lucide="check" style="width:12px;height:12px;"></i> Save
            </button>
          </td>
        </tr>
      `;
    }).join('');

    tbody.querySelectorAll('.btn-save-policy').forEach(btn => {
      btn.addEventListener('click', () => {
        const pId = btn.dataset.id;
        this.savePolicy(pId);
      });
    });

    if (window.lucide) window.lucide.createIcons();
  }

  async savePolicy(policyId) {
    const row = document.querySelector(`tr[data-policy-id="${policyId}"]`);
    if (!row) return;

    const cooldown = parseInt(row.querySelector('[data-field="cooldown_minutes"]').value, 10);
    const attempts = parseInt(row.querySelector('[data-field="max_attempts"]').value, 10);
    const discount = parseFloat(row.querySelector('[data-field="discount_allowed_pct"]').value);

    try {
      await ApiClient.updatePolicy(policyId, {
        cooldown_minutes: cooldown,
        max_attempts: attempts,
        discount_allowed_pct: discount
      });
      if (window.app) {
        window.app.showToast(`Policy ${policyId} updated successfully!`, 'success');
      }
    } catch (err) {
      if (window.app) {
        window.app.showToast(`Could not update policy: ${err.message}`, 'danger');
      }
    }
  }

  bindEvents() {
    const resetBtn = document.getElementById('btn-reset-policies');
    if (resetBtn) {
      resetBtn.addEventListener('click', async () => {
        try {
          this.policies = await ApiClient.resetPolicies();
          this.renderTable();
          if (window.app) window.app.showToast('Policy Matrix reset to defaults.', 'info');
        } catch (err) {
          console.error(err);
        }
      });
    }
  }
}

window.PolicyEditorController = PolicyEditorController;
