/**
 * Ai Revenue Recovery API Client
 * Interfaces with FastAPI endpoints at /api/*
 */

const API_BASE = window.location.origin.includes('localhost') || window.location.origin.includes('127.0.0.1')
  ? `${window.location.origin}/api`
  : 'http://127.0.0.1:8000/api';

class ApiClient {
  static authHeaders(extra = {}) {
    const headers = { ...extra };
    const apiKey = window.localStorage ? window.localStorage.getItem('REVRECOVER_API_KEY') : null;
    if (apiKey) headers['X-API-Key'] = apiKey;
    return headers;
  }
  static async get(endpoint) {
    try {
      const res = await fetch(`${API_BASE}${endpoint}`, {
        headers: this.authHeaders({ 'Accept': 'application/json' })
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}: ${res.statusText}`);
      return await res.json();
    } catch (err) {
      console.warn(`API GET ${endpoint} failed:`, err);
      throw err;
    }
  }

  static async post(endpoint, body = {}, params = {}) {
    try {
      const url = new URL(`${API_BASE}${endpoint}`);
      Object.keys(params).forEach(k => url.searchParams.append(k, params[k]));
      
      const res = await fetch(url.toString(), {
        method: 'POST',
        headers: this.authHeaders({
          'Content-Type': 'application/json',
          'Accept': 'application/json'
        }),
        body: JSON.stringify(body)
      });
      if (!res.ok) {
        const errorData = await res.json().catch(() => ({}));
        throw new Error(errorData.detail || `HTTP ${res.status}: ${res.statusText}`);
      }
      return await res.json();
    } catch (err) {
      console.warn(`API POST ${endpoint} failed:`, err);
      throw err;
    }
  }

  static async put(endpoint, body = {}) {
    try {
      const res = await fetch(`${API_BASE}${endpoint}`, {
        method: 'PUT',
        headers: this.authHeaders({
          'Content-Type': 'application/json',
          'Accept': 'application/json'
        }),
        body: JSON.stringify(body)
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}: ${res.statusText}`);
      return await res.json();
    } catch (err) {
      console.warn(`API PUT ${endpoint} failed:`, err);
      throw err;
    }
  }

  // Specific API calls
  static fetchMetrics() {
    return this.get('/metrics/summary');
  }

  static fetchHealth() {
    return fetch(`${window.location.origin}/health`, { headers: this.authHeaders({ 'Accept': 'application/json' }) })
      .then(res => {
        if (!res.ok) throw new Error(`HTTP ${res.status}: ${res.statusText}`);
        return res.json();
      });
  }

  static fetchAuditLogs(limit = 50, offset = 0, status = null, search = null) {
    let q = `/audit/logs?limit=${limit}&offset=${offset}`;
    if (status && status !== 'ALL') q += `&status=${encodeURIComponent(status)}`;
    if (search) q += `&search=${encodeURIComponent(search)}`;
    return this.get(q);
  }

  static fetchSampleEvents() {
    return this.get('/events/samples');
  }

  static runRecoveryPipeline(payload, simulateOutcome = true) {
    return this.post('/recovery/run', payload, { simulate_outcome: simulateOutcome });
  }

  static previewRecovery(payload) {
    return this.post('/recovery/preview', payload);
  }

  static fetchPolicies() {
    return this.get('/policy/table');
  }

  static updatePolicy(policyId, updates) {
    return this.put(`/policy/rule/${policyId}`, updates);
  }

  static resetPolicies() {
    return this.post('/policy/reset');
  }

  static fetchGuardrailsStatus() {
    return this.get('/policy/guardrails/status');
  }

  static simulateVoiceCall(scenarioKey, eventPayload) {
    return this.post('/voice/simulate', {
      scenario: scenarioKey,
      event: eventPayload
    });
  }

  static fetchVoiceScenarios() {
    return this.get('/voice/scenarios');
  }

  static lockPtp(eventId, ptpDate, amount, phone) {
    return this.post('/voice/lock-ptp', {
      event_id: eventId,
      ptp_date: ptpDate,
      amount: amount,
      customer_phone: phone
    });
  }

  static runBatchSimulation(totalEvents = 1000, resetFirst = true) {
    return this.post('/simulator/batch', {}, { total_events: totalEvents, reset_first: resetFirst });
  }

  static resetAuditLedger() {
    return this.post('/audit/reset');
  }
}

window.ApiClient = ApiClient;
