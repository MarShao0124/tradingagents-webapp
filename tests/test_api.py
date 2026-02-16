import time
from fastapi.testclient import TestClient

from backend.app import app

client = TestClient(app)


def _start_mock_run(risk_level="balanced"):
    payload = {
        "symbol": "NVDA",
        "trade_date": "2026-01-15",
        "timeframe": "1d",
        "risk_level": risk_level,
        "research_depth": 1,
        "analysts": ["market", "social", "news", "fundamentals"],
        "llm_provider": "openai",
        "deep_model": "gpt-5.2",
        "quick_model": "gpt-5-mini",
        "mock_mode": True,
    }
    r = client.post("/api/run", json=payload)
    assert r.status_code == 200
    return r.json()["run_id"]


def _wait_done(run_id):
    deadline = time.time() + 8
    status = None
    data = None
    while time.time() < deadline:
        rr = client.get(f"/api/run/{run_id}")
        assert rr.status_code == 200
        data = rr.json()
        status = data["status"]
        if status in ("completed", "failed"):
            break
        time.sleep(0.2)
    return status, data


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["ok"] is True


def test_run_lifecycle_mock():
    run_id = _start_mock_run(risk_level="aggressive")
    status, data = _wait_done(run_id)

    assert status == "completed"
    assert data["result"]["mode"] == "mock"
    assert "decision" in data["result"]
    assert len(data["logs"]) >= 1
    assert data["result"]["risk_gate"]["applied"] is True


def test_watchboard_and_ledger():
    run_id = _start_mock_run(risk_level="conservative")
    status, _ = _wait_done(run_id)
    assert status == "completed"

    w = client.get("/api/watchboard")
    assert w.status_code == 200
    wj = w.json()
    assert "totals" in wj
    assert wj["totals"]["all"] >= 1

    l = client.get("/api/ledger")
    assert l.status_code == 200
    items = l.json()["items"]
    assert isinstance(items, list)
    assert any(i["run_id"] == run_id for i in items)


def test_sse_stream_endpoint_exists():
    run_id = _start_mock_run()
    with client.stream("GET", f"/api/run/{run_id}/stream") as resp:
        assert resp.status_code == 200
        first = next(resp.iter_lines())
        assert "event: connected" in first
