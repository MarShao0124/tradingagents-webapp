import time
from fastapi.testclient import TestClient

from backend.app import app

client = TestClient(app)


def test_health():
    r = client.get('/health')
    assert r.status_code == 200
    assert r.json()['ok'] is True


def test_run_lifecycle_mock():
    payload = {
        'symbol': 'NVDA',
        'trade_date': '2026-01-15',
        'timeframe': '1d',
        'risk_level': 'balanced',
        'research_depth': 1,
        'analysts': ['market', 'social', 'news', 'fundamentals'],
        'llm_provider': 'openai',
        'deep_model': 'gpt-5.2',
        'quick_model': 'gpt-5-mini',
        'mock_mode': True,
    }
    r = client.post('/api/run', json=payload)
    assert r.status_code == 200
    run_id = r.json()['run_id']

    deadline = time.time() + 8
    status = None
    while time.time() < deadline:
        rr = client.get(f'/api/run/{run_id}')
        assert rr.status_code == 200
        data = rr.json()
        status = data['status']
        if status in ('completed', 'failed'):
            break
        time.sleep(0.2)

    assert status == 'completed'
    assert data['result']['mode'] == 'mock'
    assert 'decision' in data['result']
    assert len(data['logs']) >= 1
