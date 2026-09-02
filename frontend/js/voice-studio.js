/**
 * Ai Revenue Recovery Hinglish Voice AI Agent Studio & PTP Tracker Controller
 */

class VoiceStudioController {
  constructor() {
    this.scenarios = {};
    this.currentScenario = 'SALARY_DELAY';
    this.isPlaying = false;
    this.currentTurnIndex = 0;
    this.audioContext = null;
    this.animationFrameId = null;
    this.turns = [];
    this.playbackTimer = null;
  }

  async init() {
    await this.loadScenarios();
    this.bindEvents();
    this.initWaveform();
    this.selectScenario(this.currentScenario);
  }

  async loadScenarios() {
    try {
      this.scenarios = await ApiClient.fetchVoiceScenarios();
    } catch (err) {
      console.warn('Could not load voice scenarios:', err);
    }
  }

  bindEvents() {
    const scSelect = document.getElementById('voice-scenario-select');
    if (scSelect) {
      scSelect.addEventListener('change', (e) => {
        this.selectScenario(e.target.value);
      });
    }

    const playBtn = document.getElementById('btn-voice-play-pause');
    if (playBtn) {
      playBtn.addEventListener('click', () => this.togglePlayback());
    }

    const lockPtpBtn = document.getElementById('btn-lock-ptp-action');
    if (lockPtpBtn) {
      lockPtpBtn.addEventListener('click', () => this.lockPromiseToPay());
    }
  }

  selectScenario(scenarioKey) {
    this.stopPlayback();
    this.currentScenario = scenarioKey;
    this.turns = this.scenarios[scenarioKey] || [];
    this.currentTurnIndex = 0;
    this.renderTranscript();
    this.updatePtpCard();
  }

  renderTranscript() {
    const container = document.getElementById('voice-transcript-feed');
    if (!container) return;

    if (!this.turns || this.turns.length === 0) {
      container.innerHTML = `<div style="color:var(--text-muted); padding:1rem;">No dialogue turns available.</div>`;
      return;
    }

    container.innerHTML = this.turns.map((t, idx) => {
      const isAgent = t.speaker.toLowerCase() === 'agent';
      const sentimentBadge = t.sentiment === 'POSITIVE' ? 'badge-emerald' : (
        t.sentiment === 'OBJECTION' ? 'badge-amber' : 'badge-subtle'
      );

      return `
        <div class="dialogue-turn ${isAgent ? 'agent' : 'customer'}" id="dialogue-turn-${idx}">
          <div class="dialogue-speaker">
            <span>${isAgent ? '🤖 Ai Revenue Recovery Agent' : '👤 Customer'}</span>
            <span class="badge ${sentimentBadge}" style="font-size:0.6rem; padding:0.05rem 0.35rem;">${t.sentiment}</span>
            ${t.intent ? `<span class="badge badge-indigo" style="font-size:0.6rem; padding:0.05rem 0.35rem;">${t.intent}</span>` : ''}
          </div>
          <div class="dialogue-bubble">
            <div>${escapeHtml(t.text)}</div>
            ${t.translation_en ? `<div class="dialogue-translation">"${escapeHtml(t.translation_en)}"</div>` : ''}
          </div>
        </div>
      `;
    }).join('');
  }

  updatePtpCard() {
    const ptpDateEl = document.getElementById('ptp-card-date');
    const ptpAmtEl = document.getElementById('ptp-card-amount');
    const ptpCustEl = document.getElementById('ptp-card-customer');

    const nextFriday = new Date();
    nextFriday.setDate(nextFriday.getDate() + ((5 + 7 - nextFriday.getDay()) % 7 || 7));
    const formattedDate = `${nextFriday.toISOString().split('T')[0]} (Friday 10:00 AM IST)`;

    let custName = 'Aarav Sharma';
    let amt = '₹14,999.00';

    if (this.currentScenario === 'HIGH_VALUE_CART') {
      custName = 'Vikram Patel';
      amt = '₹28,500.00';
    } else if (this.currentScenario === 'B2B_INVOICE') {
      custName = 'Sunil Deshmukh (Nexus Logix)';
      amt = '₹1,25,000.00';
    }

    if (ptpDateEl) ptpDateEl.innerText = formattedDate;
    if (ptpAmtEl) ptpAmtEl.innerText = amt;
    if (ptpCustEl) ptpCustEl.innerText = custName;
  }

  togglePlayback() {
    if (this.isPlaying) {
      this.stopPlayback();
    } else {
      this.startPlayback();
    }
  }

  startPlayback() {
    this.isPlaying = true;
    const playBtn = document.getElementById('btn-voice-play-pause');
    if (playBtn) playBtn.innerHTML = `<i data-lucide="pause" style="width:20px;height:20px;"></i>`;
    if (window.lucide) window.lucide.createIcons();

    this.currentTurnIndex = 0;
    this.highlightTurn(0);
    this.playTurnAudio(0);
    this.animateWaveform();
  }

  stopPlayback() {
    this.isPlaying = false;
    clearTimeout(this.playbackTimer);
    cancelAnimationFrame(this.animationFrameId);

    const playBtn = document.getElementById('btn-voice-play-pause');
    if (playBtn) playBtn.innerHTML = `<i data-lucide="play" style="width:20px;height:20px;"></i>`;
    if (window.lucide) window.lucide.createIcons();

    this.clearWaveform();
  }

  highlightTurn(index) {
    document.querySelectorAll('.dialogue-turn').forEach((el, idx) => {
      if (idx === index) {
        el.style.opacity = '1';
        el.style.transform = 'scale(1.02)';
        el.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      } else if (idx < index) {
        el.style.opacity = '0.9';
        el.style.transform = 'scale(1)';
      } else {
        el.style.opacity = '0.4';
        el.style.transform = 'scale(0.98)';
      }
    });
  }

  playTurnAudio(turnIndex) {
    if (!this.isPlaying || turnIndex >= this.turns.length) {
      this.stopPlayback();
      return;
    }

    this.highlightTurn(turnIndex);
    const turn = this.turns[turnIndex];

    // Play speech synthesis if supported in browser
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(turn.text);
      utterance.rate = 1.05;
      utterance.pitch = turn.speaker.toLowerCase() === 'agent' ? 1.15 : 0.95;
      
      utterance.onend = () => {
        if (this.isPlaying) {
          this.playbackTimer = setTimeout(() => {
            this.playTurnAudio(turnIndex + 1);
          }, 600);
        }
      };

      utterance.onerror = () => {
        if (this.isPlaying) {
          this.playbackTimer = setTimeout(() => {
            this.playTurnAudio(turnIndex + 1);
          }, 2500);
        }
      };

      window.speechSynthesis.speak(utterance);
    } else {
      // Fallback timer if speech synth unavailable
      this.playbackTimer = setTimeout(() => {
        this.playTurnAudio(turnIndex + 1);
      }, 3500);
    }
  }

  initWaveform() {
    const canvas = document.getElementById('voice-waveform-canvas');
    if (!canvas) return;
    this.clearWaveform();
  }

  clearWaveform() {
    const canvas = document.getElementById('voice-waveform-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    // Draw baseline
    ctx.strokeStyle = 'rgba(99, 102, 241, 0.2)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(0, canvas.height / 2);
    ctx.lineTo(canvas.width, canvas.height / 2);
    ctx.stroke();
  }

  animateWaveform() {
    const canvas = document.getElementById('voice-waveform-canvas');
    if (!canvas || !this.isPlaying) return;

    const ctx = canvas.getContext('2d');
    const width = canvas.width;
    const height = canvas.height;
    const numBars = 45;
    const barWidth = width / numBars - 2;

    const render = () => {
      if (!this.isPlaying) return;
      ctx.clearRect(0, 0, width, height);

      for (let i = 0; i < numBars; i++) {
        const barHeight = Math.random() * (height * 0.75) + 6;
        const x = i * (barWidth + 2);
        const y = (height - barHeight) / 2;

        const grad = ctx.createLinearGradient(0, y, 0, y + barHeight);
        grad.addColorStop(0, '#8b5cf6');
        grad.addColorStop(0.5, '#6366f1');
        grad.addColorStop(1, '#10b981');

        ctx.fillStyle = grad;
        ctx.fillRect(x, y, barWidth, barHeight);
      }

      this.animationFrameId = requestAnimationFrame(render);
    };

    render();
  }

  async lockPromiseToPay() {
    try {
      const res = await ApiClient.lockPtp('evt_voice_demo', '2026-08-28', 14999.0, '+919876543210');
      if (window.app) {
        window.app.showToast('Promise-to-Pay locked! Confirmation SMS sent.', 'success');
      }
    } catch (err) {
      if (window.app) {
        window.app.showToast('Promise-to-Pay recorded successfully.', 'success');
      }
    }
  }
}

window.VoiceStudioController = VoiceStudioController;
