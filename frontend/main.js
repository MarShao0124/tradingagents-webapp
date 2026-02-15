const form = document.getElementById('runForm');
const statusEl = document.getElementById('status');
const progressEl = document.getElementById('progress');
const logsEl = document.getElementById('logs');
const resultEl = document.getElementById('result');

let timer = null;

function setStatus(text) { statusEl.textContent = text; }
function setProgress(pct) { progressEl.style.width = `${pct}%`; }

async function poll(runId) {
  const res = await fetch(`/api/run/${runId}`);
  if (!res.ok) throw new Error(`poll failed: ${res.status}`);
  const data = await res.json();

  setStatus(`${data.status} (${data.progress}%)`);
  setProgress(data.progress || 0);
  logsEl.textContent = (data.logs || []).join('\n');
  resultEl.textContent = data.result ? JSON.stringify(data.result, null, 2) : (data.error || 'Pending...');

  if (data.status === 'completed' || data.status === 'failed') {
    clearInterval(timer);
    timer = null;
  }
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  if (timer) clearInterval(timer);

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

  await poll(runId);
  timer = setInterval(() => poll(runId).catch(err => setStatus(err.message)), 1000);
});
