/**
 * Ai Revenue Recovery Interactive 5-Stage Pipeline Studio Controller
 */

class PipelineController {
  constructor() {
    this.sampleScenarios = [];
    this.currentScenarioIndex = 0;
    this.isExecuting = false;
  }

  async init() {
    await this.loadSampleScenarios();
    this.bindEvents();
    if (this.sampleScenarios.length > 0) {
      this.selectScenario(0);
    }
  }

  async loadSampleScenarios() {
    try {
      this.sampleScenarios = await ApiClient.fetchSampleEvents();
      this.renderScenarioSelectors();
    } catch (err) {
      console.warn('Could not load samples from backend, using fallbacks:', err);
      this.sampleScenarios = this.getFallbackSamples();
      this.renderScenarioSelectors();
    }
  }

  renderScenarioSelectors() {
    const grid = document.getElementById('scenario-selector-grid');
    if (!grid) return;

    grid.innerHTML = this.sampleScenarios.map((sc, idx) => `
      <div class="scenario-card ${idx === this.currentScenarioIndex ? 'active' : ''}" data-index="${idx}">
        <div class="sc-tag">${sc.trigger_type.replace(/_/g, ' ')}</div>
        <div class="sc-title">${escapeHtml(sc.title)}</div>
        <div class="sc-amount">${sc.payload.amount ? '₹' + Number(sc.payload.amount).toLocaleString('en-IN') : (sc.payload.cart_total ? '₹' + Number(sc.payload.cart_total).toLocaleString('en-IN') : '₹' + Number(sc.payload.invoice_amount || 0).toLocaleString('en-IN'))}</div>
      </div>
    `).join('');

    grid.querySelectorAll('.scenario-card').forEach(card => {
      card.addEventListener('click', (e) => {
        const idx = parseInt(card.dataset.index, 10);
        this.selectScenario(idx);
      });
    });
  }

  selectScenario(index) {
    this.currentScenarioIndex = index;
    document.querySelectorAll('.scenario-card').forEach((c, idx) => {
      c.classList.toggle('active', idx === index);
    });

    const sc = this.sampleScenarios[index];
    if (!sc) return;

    const descEl = document.getElementById('pipeline-scenario-desc');
    const jsonPreviewEl = document.getElementById('pipeline-raw-payload-preview');

    if (descEl) descEl.innerText = sc.description;
    if (jsonPreviewEl) jsonPreviewEl.innerText = JSON.stringify(sc.payload, null, 2);
  }

  bindEvents() {
    const runBtn = document.getElementById('btn-run-pipeline');
    if (runBtn) {
      runBtn.addEventListener('click', () => this.executeCurrentScenario());
    }

    const customBtn = document.getElementById('btn-custom-event');
    if (customBtn) {
      customBtn.addEventListener('click', () => this.openCustomEventModal());
    }
  }

  async executeCurrentScenario() {
    if (this.isExecuting) return;
    this.isExecuting = true;

    const runBtn = document.getElementById('btn-run-pipeline');
    if (runBtn) {
      runBtn.disabled = true;
      runBtn.innerHTML = `<span class="wave-bar" style="height:14px;"></span> Running AI Brain...`;
    }

    this.resetStepper();

    const sc = this.sampleScenarios[this.currentScenarioIndex];
    const payload = sc ? sc.payload : {};

    try {
      // Step 1: Ingest
      this.setStepActive(1);
      await this.sleep(200);

      // Trigger actual execution on backend
      const result = await ApiClient.runRecoveryPipeline(payload, true);

      // Step 2: Diagnose
      this.setStepCompleted(1);
      this.setStepActive(2);
      this.renderStage1(result.event);
      await this.sleep(300);

      // Step 3: Policy Decision
      this.setStepCompleted(2);
      this.setStepActive(3);
      this.renderStage2(result.diagnosis);
      await this.sleep(300);

      // Step 4: Multi-channel Execution
      this.setStepCompleted(3);
      this.setStepActive(4);
      this.renderStage3(result.decision);
      await this.sleep(300);

      // Step 5: Audit & Cryptographic Hash
      this.setStepCompleted(4);
      this.setStepActive(5);
      this.renderStage4(result.decision, result.execution_result, result.audit_entry);
      await this.sleep(200);

      this.setStepCompleted(5);
      this.renderStage5(result.audit_entry, result.pipeline_duration_ms);

      if (window.app) {
        window.app.showToast('Recovery pipeline completed successfully!', 'success');
        if (window.app.dashboard) {
          window.app.dashboard.loadMetrics();
          window.app.dashboard.loadRecentActivity();
        }
      }
    } catch (err) {
      console.error('Pipeline execution error:', err);
      if (window.app) {
        window.app.showToast(`Execution failed: ${err.message}`, 'danger');
      }
    } finally {
      this.isExecuting = false;
      if (runBtn) {
        runBtn.disabled = false;
        runBtn.innerHTML = `<i data-lucide="play" style="width:16px;height:16px;"></i> Execute 5-Stage Brain`;
        if (window.lucide) window.lucide.createIcons();
      }
    }
  }

  resetStepper() {
    for (let i = 1; i <= 5; i++) {
      const node = document.getElementById(`step-node-${i}`);
      if (node) {
        node.classList.remove('active', 'completed');
      }
    }
    const lineActive = document.getElementById('stepper-line-active');
    if (lineActive) lineActive.style.width = '0%';
  }

  setStepActive(stepNum) {
    const node = document.getElementById(`step-node-${stepNum}`);
    if (node) node.classList.add('active');

    const lineActive = document.getElementById('stepper-line-active');
    if (lineActive) {
      const pct = Math.max(0, ((stepNum - 1) / 4) * 100);
      lineActive.style.width = `${pct}%`;
    }
  }

  setStepCompleted(stepNum) {
    const node = document.getElementById(`step-node-${stepNum}`);
    if (node) {
      node.classList.remove('active');
      node.classList.add('completed');
    }
  }

  renderStage1(event) {
    const el = document.getElementById('stage-output-1');
    if (!el) return;
    el.innerHTML = `
      <div class="stage-row"><span class="stage-row-label">Event ID</span><span class="stage-row-val mono" style="font-size:0.75rem;">${event.event_id}</span></div>
      <div class="stage-row"><span class="stage-row-label">Source</span><span class="badge badge-indigo">${event.source}</span></div>
      <div class="stage-row"><span class="stage-row-label">Customer</span><span class="stage-row-val">${escapeHtml(event.customer.name)} (${event.customer.tier})</span></div>
      <div class="stage-row"><span class="stage-row-label">Amount</span><span class="stage-row-val mono" style="color:var(--accent-success-light);">₹${Number(event.financial.amount).toLocaleString('en-IN', {minimumFractionDigits:2})}</span></div>
      <div class="stage-row"><span class="stage-row-label">Payment Instrument</span><span class="stage-row-val">${event.financial.payment_method}</span></div>
    `;
  }

  renderStage2(diagnosis) {
    const el = document.getElementById('stage-output-2');
    if (!el) return;
    const isRule = diagnosis.engine_type === 'DETERMINISTIC_RULES';
    const badgeClass = isRule ? 'badge-emerald' : 'badge-violet';

    el.innerHTML = `
      <div class="stage-row"><span class="stage-row-label">Engine</span><span class="badge ${badgeClass}">${isRule ? 'Sub-2ms Rules' : 'LLM Fallback'}</span></div>
      <div class="stage-row"><span class="stage-row-label">Root Cause</span><span class="stage-row-val" style="color:var(--accent-primary-light);">${diagnosis.root_cause}</span></div>
      <div class="stage-row"><span class="stage-row-label">Confidence</span><span class="stage-row-val mono">${(diagnosis.confidence * 100).toFixed(0)}%</span></div>
      <div class="stage-row"><span class="stage-row-label">Latency</span><span class="stage-row-val mono" style="color:var(--accent-success-light);">${(diagnosis.latency_ms || 1.2).toFixed(2)} ms</span></div>
      <div style="margin-top:0.4rem; padding:0.5rem; background:rgba(0,0,0,0.3); border-radius:var(--radius-sm); font-size:0.75rem; color:var(--text-secondary); line-height:1.3;">
        ${escapeHtml(diagnosis.explanation)}
      </div>
    `;
  }

  renderStage3(decision) {
    const el = document.getElementById('stage-output-3');
    if (!el) return;
    const guardrailPassed = decision.guardrails.passed;
    const dndActive = decision.guardrails.dnd_active;

    el.innerHTML = `
      <div class="stage-row"><span class="stage-row-label">Matched Policy</span><span class="stage-row-val" style="font-weight:700;">${decision.matched_policy_id}</span></div>
      <div class="stage-row"><span class="stage-row-label">Strategy</span><span class="stage-row-val" style="font-size:0.75rem;">${decision.action_strategy}</span></div>
      <div class="stage-row"><span class="stage-row-label">Assigned Channel</span><span class="badge badge-indigo">${decision.channel_tier}</span></div>
      <div class="stage-row"><span class="stage-row-label">TRAI DND State</span><span class="badge ${dndActive ? 'badge-amber' : 'badge-emerald'}">${dndActive ? 'QUEUED (Night)' : 'CLEAR (Day)'}</span></div>
      <div class="stage-row"><span class="stage-row-label">Guardrail Verdict</span><span class="badge ${guardrailPassed ? 'badge-emerald' : 'badge-rose'}">${guardrailPassed ? 'PASSED' : 'HALTED'}</span></div>
    `;
  }

  renderStage4(decision, execResult, auditEntry) {
    const el = document.getElementById('stage-output-4');
    if (!el) return;

    const statusBadgeClass = (status) => {
      const normalized = String(status || '').toUpperCase();
      if (normalized.includes('FAILED') || normalized.includes('REFUSAL')) return 'badge-rose';
      if (normalized.includes('SUBMITTED') || normalized.includes('DISPATCHED') || normalized.includes('INITIATED') || normalized.includes('QUEUED')) return 'badge-amber';
      return 'badge-emerald';
    };

    const providerMeta = (label, provider, status, externalId, error, live) => `
      <div class="provider-meta">
        <div class="stage-row"><span class="stage-row-label">${label}</span><span class="badge ${live ? 'badge-emerald' : 'badge-subtle'}">${live ? 'LIVE' : 'SIM'}</span></div>
        <div class="stage-row"><span class="stage-row-label">Provider</span><span class="stage-row-val mono">${escapeHtml(provider || 'simulation')}</span></div>
        <div class="stage-row"><span class="stage-row-label">Provider Status</span><span class="badge ${statusBadgeClass(status)}">${escapeHtml(status || 'SIMULATED')}</span></div>
        ${externalId ? `<div class="stage-row"><span class="stage-row-label">Provider ID</span><span class="stage-row-val mono" style="font-size:0.68rem;">${escapeHtml(externalId)}</span></div>` : ''}
        ${error ? `<div style="margin-top:0.35rem; color:var(--accent-warning-light); font-size:0.72rem;">${escapeHtml(error)}</div>` : ''}
      </div>
    `;

    let content = '';
    if (execResult && execResult.status === 'QUEUED_DND') {
      el.innerHTML = `
        <div class="stage-row"><span class="stage-row-label">Execution State</span><span class="badge badge-amber">QUEUED DND</span></div>
        <div class="stage-row"><span class="stage-row-label">Channel</span><span class="stage-row-val">${escapeHtml(execResult.channel || decision.channel_tier)}</span></div>
        <div class="stage-row"><span class="stage-row-label">Release Time</span><span class="stage-row-val mono" style="color:var(--accent-warning-light);">${escapeHtml(execResult.scheduled_at || decision.scheduled_at)}</span></div>
        <div class="provider-meta">${escapeHtml(execResult.reason || 'Customer-facing outreach held for compliance.')}</div>
      `;
      return;
    }

    if (decision.channel_tier === 'TIER_0_SILENT_RETRY') {
      content = `
        <div class="stage-row"><span class="stage-row-label">Method</span><span class="stage-row-val">Silent Bank Retry</span></div>
        <div class="stage-row"><span class="stage-row-label">Bank Switch</span><span class="stage-row-val">${escapeHtml(execResult ? execResult.target_bank_switch : 'Scheduled PSP')}</span></div>
        <div class="stage-row"><span class="stage-row-label">Retry Outcome</span><span class="badge ${statusBadgeClass(execResult && execResult.retry_outcome)}">${escapeHtml((execResult && execResult.retry_outcome) || auditEntry.status)}</span></div>
        <div class="stage-row"><span class="stage-row-label">Outreach Cost</span><span class="stage-row-val mono" style="color:var(--accent-success-light);">INR 0.00</span></div>
        ${execResult ? providerMeta('Retry Handoff', execResult.retry_provider, execResult.provider_status, execResult.retry_provider_job_id, execResult.provider_error, execResult.dispatched_live) : ''}
      `;
    } else if (decision.channel_tier === 'TIER_1_MESSAGE_LINK') {
      const payUrl = execResult && execResult.dynamic_pay_url ? execResult.dynamic_pay_url : '';
      content = `
        <div class="stage-row"><span class="stage-row-label">Channel</span><span class="stage-row-val">${escapeHtml(execResult ? execResult.sub_channel : 'Message')}</span></div>
        <div class="stage-row"><span class="stage-row-label">Conversion State</span><span class="badge ${statusBadgeClass(execResult && execResult.conversion_outcome)}">${escapeHtml((execResult && execResult.conversion_outcome) || auditEntry.status)}</span></div>
        <div class="stage-row"><span class="stage-row-label">Discount Applied</span><span class="badge badge-amber">${decision.discount_pct || 0}% OFF</span></div>
        ${payUrl ? `<div class="stage-row"><span class="stage-row-label">Pay URL</span><a class="stage-row-val mono provider-link" style="font-size:0.68rem;" href="${escapeHtml(payUrl)}" target="_blank" rel="noopener">${escapeHtml(payUrl.replace(/^https?:\/\//, '').slice(0, 42))}</a></div>` : ''}
        ${execResult ? providerMeta('Payment Link', execResult.payment_provider, execResult.payment_provider_status, execResult.payment_provider_link_id, execResult.provider_error, execResult.dispatched_live) : ''}
        ${execResult ? providerMeta('Message Dispatch', execResult.message_provider, execResult.message_provider_status, execResult.message_provider_message_id, null, execResult.dispatched_live) : ''}
      `;
    } else if (decision.channel_tier === 'TIER_2_VOICE_CALL') {
      content = `
        <div class="stage-row"><span class="stage-row-label">Voice Agent</span><span class="stage-row-val">Hinglish Recovery Call</span></div>
        <div class="stage-row"><span class="stage-row-label">Call State</span><span class="badge ${statusBadgeClass(execResult && execResult.conversion_outcome)}">${escapeHtml((execResult && execResult.conversion_outcome) || auditEntry.status)}</span></div>
        <div class="stage-row"><span class="stage-row-label">PTP Date</span><span class="stage-row-val mono" style="color:var(--accent-warning-light);">${escapeHtml(auditEntry.ptp_date || 'Awaiting callback')}</span></div>
        ${execResult ? providerMeta('Voice Dispatch', execResult.voice_provider, execResult.provider_status, execResult.voice_provider_call_id, execResult.provider_error, execResult.dispatched_live) : ''}
      `;
    } else {
      content = `
        <div style="color:var(--text-muted);">Action suppressed per policy guardrails.</div>
        <div class="provider-meta">${escapeHtml(decision.guardrails && decision.guardrails.halt_reason ? decision.guardrails.halt_reason : 'No provider dispatch attempted.')}</div>
      `;
    }

    el.innerHTML = content;
  }

  renderStage5(auditEntry, pipelineDuration) {
    const el = document.getElementById('stage-output-5');
    if (!el) return;

    el.innerHTML = `
      <div class="stage-row"><span class="stage-row-label">Pipeline Duration</span><span class="stage-row-val mono" style="color:var(--accent-success-light);">${(pipelineDuration || 14.5).toFixed(2)} ms</span></div>
      <div class="stage-row"><span class="stage-row-label">Amount Recovered</span><span class="stage-row-val mono" style="font-weight:700; color:var(--accent-success-light);">₹${Number(auditEntry.amount_recovered).toLocaleString('en-IN', {minimumFractionDigits:2})}</span></div>
      <div class="stage-row"><span class="stage-row-label">Attribution</span><span class="badge badge-indigo">${auditEntry.attribution_tier}</span></div>
      <div style="margin-top:0.4rem;">
        <div class="stage-row-label" style="margin-bottom:0.2rem;">SHA-256 Cryptographic Hash</div>
        <div class="mono" style="font-size:0.68rem; word-break:break-all; background:rgba(0,0,0,0.4); padding:0.4rem; border-radius:var(--radius-sm); border:1px solid var(--border-subtle); color:var(--accent-primary-light);">
          ${auditEntry.audit_hash}
        </div>
      </div>
    `;
  }

  sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
  }

  getFallbackSamples() {
    return [
      {
        id: 'sample_bank_outage',
        title: 'HDFC Bank Switch Timeout',
        trigger_type: 'PAYMENT_GATEWAY',
        description: 'Peak hour UPI switch failure on ₹14,999 annual SaaS renewal.',
        payload: {
          gateway: 'razorpay',
          payment_id: 'pay_O1k892jX89',
          amount: 14999.0,
          currency: 'INR',
          customer_name: 'Aarav Sharma',
          customer_phone: '+919876543210',
          customer_email: 'aarav.sharma@example.in',
          payment_method: 'UPI',
          error_code: 'ISSUER_DOWN',
          error_description: 'NPCI switch timeout during peak bank traffic window'
        }
      },
      {
        id: 'sample_3ds_timeout',
        title: '3DS OTP Dropout',
        trigger_type: 'PAYMENT_GATEWAY',
        description: 'Customer waited 180s on bank OTP screen without submitting.',
        payload: {
          gateway: 'stripe',
          amount: 4999.0,
          currency: 'INR',
          customer_name: 'Pooja Verma',
          customer_phone: '+919811223344',
          payment_method: 'CARD',
          error_code: '3DS_TIMEOUT',
          error_description: '3D Secure customer challenge session timed out'
        }
      }
    ];
  }
}

window.PipelineController = PipelineController;
