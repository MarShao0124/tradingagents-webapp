from __future__ import annotations

import queue
import threading
import traceback
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from .adapters import TradingAgentsAdapter, RunInput
from .models import RunRequest
from .risk import apply_risk_gate
from .storage import JsonlStore


@dataclass
class RunState:
    run_id: str
    status: str = "queued"
    progress: int = 0
    logs: List[str] = field(default_factory=list)
    result: Optional[dict] = None
    error: Optional[str] = None


class RunManager:
    def __init__(self, data_dir: Optional[Path] = None) -> None:
        self._runs: Dict[str, RunState] = {}
        self._requests: Dict[str, RunRequest] = {}
        self._lock = threading.Lock()
        self._adapter = TradingAgentsAdapter()
        self._queue: queue.Queue[str] = queue.Queue()
        self._subscribers: Dict[str, List[queue.Queue[str]]] = {}
        self._store = JsonlStore(data_dir or Path(__file__).resolve().parent.parent / "data")
        self._worker = threading.Thread(target=self._worker_loop, daemon=True)
        self._worker.start()

    def start_run(self, req: RunRequest) -> str:
        run_id = str(uuid.uuid4())
        with self._lock:
            self._runs[run_id] = RunState(run_id=run_id)
            self._requests[run_id] = req
            self._store.save_run_state(self._runs[run_id])
            self._store.append_event(run_id, "queued", {"symbol": req.symbol})
        self._queue.put(run_id)
        return run_id

    def get_run(self, run_id: str) -> Optional[RunState]:
        return self._runs.get(run_id)

    def subscribe(self, run_id: str) -> queue.Queue[str]:
        q: queue.Queue[str] = queue.Queue()
        with self._lock:
            self._subscribers.setdefault(run_id, []).append(q)
        return q

    def unsubscribe(self, run_id: str, q: queue.Queue[str]) -> None:
        with self._lock:
            items = self._subscribers.get(run_id, [])
            if q in items:
                items.remove(q)

    def get_ledger(self, limit: int = 50):
        return self._store.read_ledger(limit=limit)

    def get_watchboard(self):
        with self._lock:
            runs = list(self._runs.values())
        recent = sorted(runs, key=lambda r: r.run_id, reverse=True)[:10]
        completed = [r for r in runs if r.status == "completed"]
        failed = [r for r in runs if r.status == "failed"]
        running = [r for r in runs if r.status == "running"]
        return {
            "totals": {
                "all": len(runs),
                "completed": len(completed),
                "failed": len(failed),
                "running": len(running),
            },
            "recent": [
                {
                    "run_id": r.run_id,
                    "status": r.status,
                    "progress": r.progress,
                    "decision": (r.result or {}).get("decision") if r.result else None,
                }
                for r in recent
            ],
        }

    def _emit(self, run_id: str, line: str) -> None:
        for q in self._subscribers.get(run_id, []):
            q.put(line)

    def _append_log(self, run_id: str, line: str):
        with self._lock:
            rs = self._runs[run_id]
            rs.logs.append(line)
            self._store.save_run_state(rs)
            self._store.append_event(run_id, "log", {"line": line})
        self._emit(run_id, line)

    def _set_progress(self, run_id: str, progress: int):
        with self._lock:
            self._runs[run_id].progress = progress
            self._store.save_run_state(self._runs[run_id])
            self._store.append_event(run_id, "progress", {"progress": progress})

    def _worker_loop(self):
        while True:
            run_id = self._queue.get()
            try:
                self._execute(run_id)
            finally:
                self._queue.task_done()

    def _execute(self, run_id: str):
        req = self._requests[run_id]
        with self._lock:
            self._runs[run_id].status = "running"
            self._runs[run_id].progress = 5
            self._store.save_run_state(self._runs[run_id])
            self._store.append_event(run_id, "running", {})

        try:
            self._append_log(run_id, "Run started")
            self._set_progress(run_id, 15)

            payload = RunInput(**req.model_dump())
            raw_result = self._adapter.run(payload, lambda line: self._append_log(run_id, line))
            result = apply_risk_gate(raw_result, req.risk_level.value)

            self._set_progress(run_id, 95)
            with self._lock:
                rs = self._runs[run_id]
                rs.result = result
                rs.status = "completed"
                rs.progress = 100
                rs.logs.append("Run completed")
                self._store.save_run_state(rs)
                self._store.append_event(run_id, "completed", {"decision": result.get("decision")})
                self._store.append_ledger(
                    {
                        "run_id": run_id,
                        "symbol": req.symbol,
                        "risk_level": req.risk_level.value,
                        "decision": result.get("decision"),
                        "confidence": result.get("confidence"),
                        "position_size": result.get("position_size"),
                        "status": rs.status,
                    }
                )
            self._emit(run_id, "Run completed")
        except Exception as e:
            with self._lock:
                rs = self._runs[run_id]
                rs.status = "failed"
                rs.error = str(e)
                rs.logs.append(traceback.format_exc())
                self._store.save_run_state(rs)
                self._store.append_event(run_id, "failed", {"error": str(e)})
            self._emit(run_id, f"Run failed: {e}")
