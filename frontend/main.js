const form = document.getElementById('runForm');
const statusEl = document.getElementById('status');
const progressEl = document.getElementById('progress');
const logsEl = document.getElementById('logs');
const resultEl = document.getElementById('result');
const watchboardEl = document.getElementById('watchboard');

let timer = null;
let stream = null;

function setStatus(text) { statusEl.textContent = text; }
function setProgress(pct) { progressEl.style.width = `${pct}%`; }

async function loadWatchboard() {
  const res = await fetch('/api/watchboard');
  if (!res.ok) return;
  const data = await res.json();
  watchboardEl.textContent = JSON.stringify(data, null, 2);
}

async function poll(runId) {
  const res = await fetch(`/api/run/${runId}`);
  if (!res.ok) throw new Error(`poll failed: ${res.status}`);
  const data = await res.json();

  setStatus(`${data.status} (${data.progress}%)`);
  setProgress(data.progress || 0);
  resultEl.textContent = data.result ? JSON.stringify(data.result, null, 2) : (data.error || 'Pending...');

  if (data.status === 'completed' || data.status === 'failed') {
    clearInterval(timer);
    timer = null;
    if (stream) stream.close();
    await loadWatchboard();
  }
}

function connectStream(runId) {
  if (stream) stream.close();
  stream = new EventSource(`/api/run/${runId}/stream`);
  stream.addEventListener('connected', () => {
    logsEl.textContent += '[sse] connected\n';
  });
  stream.addEventListener('log', (ev) => {
    logsEl.textContent += `${ev.data}\n`;
    logsEl.scrollTop = logsEl.scrollHeight;
  });
  stream.onerror = () => {
    if (stream) stream.close();
  };
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  if (timer) clearInterval(timer);
  if (stream) stream.close();

  const fd = new FormData(form);
  const payload = {
    symbol: fd.get('symbol'),
    trade_date: fd.get('trade_date'),
    timeframe: fd.get('timeframe'),
    risk_level: fd.get('risk_level'),
    research_depth: Number(fd.get('research_depth')),
    analysts: String(fd.get('analysts')).split(',').map(s => s.trim()).filter(Boolean),
    llm_provider: fd.get('llm_provider'),
    deep_model: fd.get('deep_model'),
    quick_model: fd.get('quick_model'),
    mock_mode: String(fd.get('mock_mode')) === 'true'
  };

  setStatus('starting...');
  setProgress(1);
  logsEl.textContent = '';
  resultEl.textContent = 'Pending...';

  const res = await fetch('/api/run', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(payload)
  });

  const data = await res.json();
  const runId = data.run_id;
  setStatus(`running: ${runId}`);

  connectStream(runId);
  await poll(runId);
  timer = setInterval(() => poll(runId).catch(err => setStatus(err.message)), 1000);
});

loadWatchboard();
