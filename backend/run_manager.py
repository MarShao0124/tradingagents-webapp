from __future__ import annotations

import threading
import traceback
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .adapters import TradingAgentsAdapter, RunInput
from .models import RunRequest


@dataclass
class RunState:
    run_id: str
    status: str = "queued"
    progress: int = 0
    logs: List[str] = field(default_factory=list)
    result: Optional[dict] = None
    error: Optional[str] = None


class RunManager:
    def __init__(self) -> None:
        self._runs: Dict[str, RunState] = {}
        self._lock = threading.Lock()
        self._adapter = TradingAgentsAdapter()

    def start_run(self, req: RunRequest) -> str:
        run_id = str(uuid.uuid4())
        with self._lock:
            self._runs[run_id] = RunState(run_id=run_id)

        t = threading.Thread(target=self._execute, args=(run_id, req), daemon=True)
        t.start()
        return run_id

    def get_run(self, run_id: str) -> Optional[RunState]:
        return self._runs.get(run_id)

    def _append_log(self, run_id: str, line: str):
        with self._lock:
            rs = self._runs[run_id]
            rs.logs.append(line)

    def _set_progress(self, run_id: str, progress: int):
        with self._lock:
            self._runs[run_id].progress = progress

    def _execute(self, run_id: str, req: RunRequest):
        with self._lock:
            self._runs[run_id].status = "running"
            self._runs[run_id].progress = 5

        try:
            self._append_log(run_id, "Run started")
            self._set_progress(run_id, 15)

            payload = RunInput(**req.model_dump())
            result = self._adapter.run(payload, lambda line: self._append_log(run_id, line))

            self._set_progress(run_id, 95)
            with self._lock:
                rs = self._runs[run_id]
                rs.result = result
                rs.status = "completed"
                rs.progress = 100
                rs.logs.append("Run completed")
        except Exception as e:
            with self._lock:
                rs = self._runs[run_id]
                rs.status = "failed"
                rs.error = str(e)
                rs.logs.append(traceback.format_exc())
