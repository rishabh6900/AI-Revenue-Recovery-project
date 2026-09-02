/**
 * Ai Revenue Recovery 1,000-Event Monte Carlo Benchmark Simulator Controller
 */

class SimulatorController {
  constructor() {
    this.isSimulating = false;
  }

  init() {
    this.bindEvents();
  }

  bindEvents() {
    const runBtn = document.getElementById('btn-run-batch-sim');
    if (runBtn) {
      runBtn.addEventListener('click', () => this.runSimulation());
    }
  }

  async runSimulation() {
    if (this.isSimulating) return;
    this.isSimulating = true;

    const countInput = document.getElementById('sim-event-count');
    const totalEvents = countInput ? parseInt(countInput.value, 10) || 1000 : 1000;

    const runBtn = document.getElementById('btn-run-batch-sim');
    const progressBox = document.getElementById('sim-progress-box');
    const progressBar = document.getElementById('sim-progress-bar');
    const statusText = document.getElementById('sim-status-text');

    if (runBtn) {
      runBtn.disabled = true;
      runBtn.innerHTML = `<span class="wave-bar" style="height:14px;"></span> Simulating ${totalEvents.toLocaleString()} Events...`;
    }

    if (progressBox) progressBox.style.display = 'block';
    if (progressBar) progressBar.style.width = '10%';
    if (statusText) statusText.innerText = `Generating ${totalEvents} synthetic multi-trigger events...`;

    try {
      // Animated progress ticks
      await this.sleep(400);
      if (progressBar) progressBar.style.width = '35%';
      if (statusText) statusText.innerText = 'Running deterministic rules (<2ms) & LLM fallback reasoners...';

      await this.sleep(400);
      if (progressBar) progressBar.style.width = '70%';
      if (statusText) statusText.innerText = 'Evaluating Master Policy Matrix & calculating Channel ROI...';

      // Call API
      const res = await ApiClient.runBatchSimulation(totalEvents, true);

      if (progressBar) progressBar.style.width = '100%';
      if (statusText) statusText.innerText = `Completed ${totalEvents} events in ${(res.duration_seconds || 1.8).toFixed(2)}s!`;

      this.renderResults(res);

      if (window.app) {
        window.app.showToast(`Batch benchmark completed! Recovered ${res.summary.gross_recovery_rate_pct.toFixed(1)}% revenue.`, 'success');
        if (window.app.dashboard) {
          window.app.dashboard.loadMetrics();
          window.app.dashboard.loadRecentActivity();
        }
      }
    } catch (err) {
      console.error('Batch simulation failed:', err);
      if (window.app) {
        window.app.showToast(`Simulation failed: ${err.message}`, 'danger');
      }
    } finally {
      this.isSimulating = false;
      if (runBtn) {
        runBtn.disabled = false;
        runBtn.innerHTML = `<i data-lucide="play-circle" style="width:16px;height:16px;"></i> Run 1,000 Event Benchmark`;
        if (window.lucide) window.lucide.createIcons();
      }
    }
  }

  renderResults(res) {
    const s = res.summary;
    const formatINR = (amt) => '₹' + Number(amt).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

    const resultsCard = document.getElementById('sim-results-card');
    if (resultsCard) resultsCard.style.display = 'block';

    const atRiskEl = document.getElementById('sim-res-at-risk');
    const recoveredEl = document.getElementById('sim-res-recovered');
    const rateEl = document.getElementById('sim-res-rate');
    const roiEl = document.getElementById('sim-res-roi');
    const durationEl = document.getElementById('sim-res-duration');

    const t0El = document.getElementById('sim-res-t0');
    const t1El = document.getElementById('sim-res-t1');
    const t2El = document.getElementById('sim-res-t2');

    if (atRiskEl) atRiskEl.innerText = formatINR(s.total_revenue_at_risk);
    if (recoveredEl) recoveredEl.innerText = formatINR(s.total_revenue_recovered);
    if (rateEl) rateEl.innerText = `${s.gross_recovery_rate_pct.toFixed(1)}%`;
    if (roiEl) roiEl.innerText = `${s.net_recovery_roi_multiple.toFixed(1)}x`;
    if (durationEl) durationEl.innerText = `${res.duration_seconds.toFixed(2)}s (${(res.events_per_second || 550).toFixed(0)} evt/s)`;

    if (t0El) t0El.innerText = formatINR(s.tier_0_recovered);
    if (t1El) t1El.innerText = formatINR(s.tier_1_recovered);
    if (t2El) t2El.innerText = formatINR(s.tier_2_recovered);
  }

  sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
  }
}

window.SimulatorController = SimulatorController;
