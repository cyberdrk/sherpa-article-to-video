"""The run log. Every line of runs/<id>/events.jsonl is one event the tracker page can show.

`say` is one plain sentence a non-engineer can read aloud. If it is not in the events, it did not happen.
"""
from __future__ import annotations
import hashlib, hmac, json, os, threading, time
from datetime import datetime, timezone
from pathlib import Path

TYPES = {"run_start", "stage_start", "decision", "check_pass", "check_fail", "repair", "rewind",
         "fallback", "cache_hit", "artifact", "hold", "stage_end", "run_end", "approval_requested"}


class EventLog:
    def __init__(self, run_dir: Path, run_id: str):
        self.path = Path(run_dir) / "events.jsonl"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.run_id = run_id
        self.seq = 0
        self.t0 = time.time()
        self._lock = threading.Lock()
        self.relay = os.environ.get("RELAY_URL")
        self.secret = os.environ.get("RELAY_SHARED_SECRET", "")
        self._buf, self._last_flush = [], time.time()
        if self.relay:
            import atexit
            atexit.register(self.flush)

    def emit(self, stage: str, type: str, say: str, detail: dict | None = None, cost_usd: float = 0.0) -> dict:
        if type not in TYPES:
            raise ValueError(f"unknown event type {type}")
        with self._lock:
            self.seq += 1
            ev = {"ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
                  "run": self.run_id, "seq": self.seq, "stage": stage, "type": type, "say": say,
                  "detail": detail or {}, "cost_usd": round(cost_usd, 4),
                  "elapsed_s": round(time.time() - self.t0, 1)}
            line = json.dumps(ev, ensure_ascii=False)
            with self.path.open("a", encoding="utf-8") as f:
                f.write(line + "\n")
        print(f"[{ev['elapsed_s']:>7.1f}s] {stage:<14} {type:<11} {say}", flush=True)
        if self.relay:
            self._buf.append(line)
            if type in ("run_end", "hold", "approval_requested") or time.time() - self._last_flush > 10:
                self.flush()
        return ev

    def flush(self) -> None:
        """Events go to the relay in batches (free-tier storage allows about 1,000 writes a day)."""
        if not self._buf:
            return
        body, self._buf, self._last_flush = "\n".join(self._buf), [], time.time()
        self._post(body)

    def _post(self, line: str) -> None:
        try:
            import requests
            sig = hmac.new(self.secret.encode(), line.encode(), hashlib.sha256).hexdigest()
            requests.post(f"{self.relay}/events/{self.run_id}", data=line.encode(),
                          headers={"content-type": "application/json", "x-signature": sig}, timeout=3)
        except Exception:
            pass  # the file is the source of truth; the relay is a convenience
