from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
from typing import Any


@dataclass(slots=True)
class TestResult:
    name: str
    success: bool
    status_code: int | None
    elapsed_ms: float
    detail: str


@dataclass(slots=True)
class LoadSummary:
    total_requests: int
    succeeded: int
    failed: int
    avg_latency_ms: float
    p95_latency_ms: float
    max_latency_ms: float
    throughput_rps: float


class Timer:
    def __enter__(self) -> "Timer":
        self.start = perf_counter()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.end = perf_counter()
        self.elapsed_ms = (self.end - self.start) * 1000
