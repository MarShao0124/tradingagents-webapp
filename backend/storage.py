from __future__ import annotations

import json
import threading
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class JsonlStore:
    def __init__(self, base_dir: Path | str) -> None:
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.runs_dir = self.base_dir / "runs"
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        self.events_path = self.base_dir / "events.jsonl"
        self.ledger_path = self.base_dir / "scorecard_ledger.jsonl"
        self._lock = threading.Lock()

    def save_run_state(self, run: Any) -> None:
        run_path = self.runs_dir / f"{run.run_id}.json"
        with self._lock:
            run_path.write_text(json.dumps(asdict(run), indent=2), encoding="utf-8")

    def append_event(self, run_id: str, event_type: str, payload: Optional[Dict[str, Any]] = None) -> None:
        rec = {
            "ts": utc_now_iso(),
            "run_id": run_id,
            "event_type": event_type,
            "payload": payload or {},
        }
        with self._lock:
            with self.events_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")

    def append_ledger(self, record: Dict[str, Any]) -> None:
        rec = {"ts": utc_now_iso(), **record}
        with self._lock:
            with self.ledger_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")

    def read_ledger(self, limit: int = 50) -> List[Dict[str, Any]]:
        if not self.ledger_path.exists():
            return []
        lines = self.ledger_path.read_text(encoding="utf-8").splitlines()
        out: List[Dict[str, Any]] = []
        for line in lines[-limit:]:
            if not line.strip():
                continue
            out.append(json.loads(line))
        return out
