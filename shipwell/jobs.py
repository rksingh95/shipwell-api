"""In-memory job queue and a worker that runs handlers."""

import threading
from typing import Callable, Dict, List, Optional

from .models import Job


class JobQueue:
    def __init__(self):
        self._lock = threading.Lock()
        self._pending: List[Job] = []
        self._all: Dict[int, Job] = {}
        self._next_id = 1
        # Test seam: called between looking at the next job and taking it.
        self._claim_pause: Callable[[], None] = lambda: None

    def enqueue(self, kind: str, payload: Optional[dict] = None) -> Job:
        with self._lock:
            job = Job(id=self._next_id, kind=kind, payload=payload or {})
            self._next_id += 1
            self._pending.append(job)
            self._all[job.id] = job
            return job

    def claim(self) -> Optional[Job]:
        """Hand the oldest pending job to exactly one caller."""
        with self._lock:
            if not self._pending:
                return None
            job = self._pending[0]
            self._claim_pause()
            self._pending.pop(0)
            job.status = "running"
            return job

    def get(self, job_id: int) -> Optional[Job]:
        return self._all.get(job_id)

    def counts(self) -> Dict[str, int]:
        out: Dict[str, int] = {}
        for job in self._all.values():
            out[job.status] = out.get(job.status, 0) + 1
        return out


class Worker:
    """Runs jobs one at a time using handlers registered by job kind."""

    def __init__(self, queue: JobQueue):
        self.queue = queue
        self.handlers: Dict[str, Callable[[dict], None]] = {}

    def register(self, kind: str, handler: Callable[[dict], None]) -> None:
        self.handlers[kind] = handler

    def run_once(self) -> Optional[Job]:
        job = self.queue.claim()
        if job is None:
            return None
        try:
            handler = self.handlers[job.kind]
            handler(job.payload)
            job.status = "done"
        except Exception as exc:
            job.status = "failed"
            job.error = "%s: %s" % (type(exc).__name__, exc)
        return job

    def drain(self) -> int:
        processed = 0
        while self.run_once() is not None:
            processed += 1
        return processed
